"""
EchoForge World Model — Milestone 1
Core data structures for the persistent world simulation.
Every entity that the tick engine and chronicle system touch lives here.
"""

from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import time
import uuid


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class RelationshipTag(Enum):
    TRUSTED = "Trusted"
    PROTECTED = "Protected"
    INDEBTED = "Indebted"
    RIVAL = "Rival"
    BLOOD_FEUD = "Blood Feud"
    HUNTED = "Hunted"
    BLACKLISTED = "Blacklisted"
    OATHBOUND = "Oathbound"
    FORMER_ALLY = "Former Ally"
    MERCANTILE_PARTNER = "Mercantile Partner"
    OCCUPIER = "Occupier"
    LIBERATOR = "Liberator"
    TRAITOR = "Traitor"


class BorderDoctrine(Enum):
    IGNORE = "Ignore trespassers"
    SHADOW = "Shadow intruders"
    TAX = "Tax passage"
    CHALLENGE = "Challenge and detain"
    EXPEL = "Expel by force"
    KILL = "Kill on sight"


class PatrolDoctrine(Enum):
    DEFEND_ROADS = "Defend roads"
    DEFEND_SETTLEMENTS = "Defend settlements"
    HUNT_SCOUTS = "Hunt scouts"
    SUPPRESS_MONSTERS = "Suppress monsters"
    INTERCEPT_RAIDS = "Intercept raids"
    PUSH_FRONTIER = "Push frontier pressure"


class LogisticsDoctrine(Enum):
    SAFE_ROUTES = "Safe routes"
    FAST_ROUTES = "Fast routes"
    HIDDEN_ROUTES = "Hidden routes"
    HEAVY_CONVOYS = "Heavy convoys"
    LIGHT_SKIRMISH = "Light skirmish movement"


class CasualtyDoctrine(Enum):
    PRESERVE_VETERANS = "Preserve veterans"
    PRESERVE_BONDED = "Preserve bonded units"
    EXPEND_RECRUITS = "Expend recruits"
    RESCUE_WOUNDED = "Rescue wounded"
    NO_RETREAT = "No retreat"


class EventType(Enum):
    COMBAT = "combat"
    PATROL_ENCOUNTER = "patrol_encounter"
    CARAVAN_LOSS = "caravan_loss"
    CARAVAN_SUCCESS = "caravan_success"
    NODE_ATTACK = "node_attack"
    NODE_DEFENSE = "node_defense"
    FACTION_RECRUITMENT = "faction_recruitment"
    CORRUPTION_SPIKE = "corruption_spike"
    RIVAL_INCURSION = "rival_incursion"
    VENGEANCE_TRIGGERED = "vengeance_triggered"
    UNIT_EVOLVED = "unit_evolved"


# ---------------------------------------------------------------------------
# Actor memory — every NPC, captain, and creature group
# ---------------------------------------------------------------------------

@dataclass
class ActorMemory:
    """Bounded 0–100 values. Only a subset surfaces to the player via tags."""
    fear: float = 0.0        # raises retreat chance, lowers risk tolerance
    vengeance: float = 0.0   # increases pursuit and retaliation motivation
    trust: float = 50.0      # cooperation, discounts, intel sharing
    distrust: float = 0.0    # raises prices, closes dialogue branches
    loyalty: float = 50.0    # willingness to defend and remain aligned
    ambition: float = 25.0   # challenge behavior, opportunism
    trauma: float = 0.0      # lowers morale recovery
    pride: float = 25.0      # morale while winning, overextension risk
    greed: float = 10.0      # theft temptation, contract bias
    honor: float = 50.0      # reduces exploitative choices, oath weight
    notoriety: float = 0.0   # how strangers react; unlocks bounty systems

    def clamp(self):
        """Keep all values in [0, 100]."""
        for attr in self.__dataclass_fields__:
            val = getattr(self, attr)
            setattr(self, attr, max(0.0, min(100.0, val)))

    def visible_tags(self) -> list[str]:
        """Return the subset a player sees as readable tags."""
        tags = []
        if self.fear > 60:
            tags.append("Fearful")
        if self.vengeance > 50:
            tags.append("Vengeful")
        if self.trust > 70:
            tags.append("Trusted Ally")
        if self.loyalty > 75:
            tags.append("Steadfast")
        if self.notoriety > 60:
            tags.append("Notorious")
        if self.pride > 75:
            tags.append("Proud")
        return tags


# ---------------------------------------------------------------------------
# Relationship record
# ---------------------------------------------------------------------------

@dataclass
class Relationship:
    source_id: str
    target_id: str
    tag: RelationshipTag
    strength: float = 50.0          # 0–100
    cause_event_id: str = ""
    region_scope: Optional[str] = None  # None = server-wide
    start_time: float = field(default_factory=time.time)
    decay_rate_per_tick: float = 0.5    # points per world tick
    escalation_threshold: float = 90.0

    def apply_decay(self):
        self.strength = max(0.0, self.strength - self.decay_rate_per_tick)

    def is_expired(self) -> bool:
        return self.strength <= 0.0


# ---------------------------------------------------------------------------
# Standing orders set — attached to a player or guild
# ---------------------------------------------------------------------------

@dataclass
class StandingOrders:
    border: BorderDoctrine = BorderDoctrine.CHALLENGE
    patrol: PatrolDoctrine = PatrolDoctrine.DEFEND_ROADS
    logistics: LogisticsDoctrine = LogisticsDoctrine.SAFE_ROUTES
    casualty: CasualtyDoctrine = CasualtyDoctrine.PRESERVE_VETERANS


# ---------------------------------------------------------------------------
# Passive tags — autochess-style modifiers that affect combat AND world sim
# ---------------------------------------------------------------------------

@dataclass
class PassiveTag:
    name: str           # e.g. "Fortress", "Trade", "Swarm", "Spirit"
    source: str         # "lord_bloodline", "guild_doctrine", "faction", etc.
    # World-sim modifiers (applied each world tick to the owning region)
    security_mod: float = 0.0
    prosperity_mod: float = 0.0
    corruption_mod: float = 0.0
    threat_mod: float = 0.0
    # Combat modifiers (applied inside resolve_combat wrapper)
    atk_multiplier: float = 1.0
    hp_multiplier: float = 1.0
    speed_mod: float = 0.0

PRESET_PASSIVES: dict[str, PassiveTag] = {
    "Fortress": PassiveTag(
        "Fortress", "lord_bloodline",
        security_mod=+5, prosperity_mod=-1, corruption_mod=-1,
        hp_multiplier=1.15
    ),
    "Trade": PassiveTag(
        "Trade", "faction",
        prosperity_mod=+6, threat_mod=+2,  # attracts raiders
        atk_multiplier=0.95
    ),
    "Spirit": PassiveTag(
        "Spirit", "guild_doctrine",
        corruption_mod=+3, security_mod=+2,
        speed_mod=+2
    ),
    "Swarm": PassiveTag(
        "Swarm", "lord_bloodline",
        threat_mod=-2, prosperity_mod=-1,
        atk_multiplier=1.1, hp_multiplier=0.85
    ),
    "Oathbound": PassiveTag(
        "Oathbound", "faction",
        security_mod=+3, corruption_mod=-2
    ),
}


# ---------------------------------------------------------------------------
# World entities
# ---------------------------------------------------------------------------

@dataclass
class WorldEvent:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    node_id: str = ""
    event_type: EventType = EventType.PATROL_ENCOUNTER
    timestamp: float = field(default_factory=time.time)
    # Structured payload — varies by event type
    attacker_id: Optional[str] = None
    defender_id: Optional[str] = None
    outcome: str = ""               # "victory", "defeat", "draw", "loss"
    resources_delta: dict = field(default_factory=dict)
    actors_affected: list[str] = field(default_factory=list)
    narrative: str = ""             # Human-readable one-liner for the chronicle

    def to_headline(self) -> str:
        return self.narrative or f"{self.event_type.value} at node {self.node_id}"


@dataclass
class Node:
    """A strategic point on the map — settlement, outpost, crossroads, etc."""
    id: str
    name: str
    controlling_faction: Optional[str] = None
    controlling_guild: Optional[str] = None
    # World variables (0–100)
    security: float = 50.0
    prosperity: float = 50.0
    loyalty: float = 50.0
    corruption: float = 10.0
    ecological_stability: float = 70.0
    supply_health: float = 60.0
    threat_pressure: float = 20.0
    # History
    conflict_log: list[str] = field(default_factory=list)
    dominant_threat: str = "none"

    def apply_passive(self, passive: PassiveTag):
        self.security = max(0, min(100, self.security + passive.security_mod))
        self.prosperity = max(0, min(100, self.prosperity + passive.prosperity_mod))
        self.corruption = max(0, min(100, self.corruption + passive.corruption_mod))
        self.threat_pressure = max(0, min(100, self.threat_pressure + passive.threat_mod))

    def status_summary(self) -> dict:
        return {
            "security": round(self.security, 1),
            "prosperity": round(self.prosperity, 1),
            "loyalty": round(self.loyalty, 1),
            "corruption": round(self.corruption, 1),
            "threat_pressure": round(self.threat_pressure, 1),
        }

    def is_unstable(self) -> bool:
        return self.corruption > 70 or self.threat_pressure > 75 or self.security < 20


@dataclass
class Region:
    """A collection of nodes sharing a biome, culture, or strategic identity."""
    id: str
    name: str
    node_ids: list[str] = field(default_factory=list)
    # Regional memory
    dominant_faction: Optional[str] = None
    recovery_level: float = 100.0   # 0 = war-scarred, 100 = thriving
    environmental_scars: list[str] = field(default_factory=list)   # "blight", "fire", etc.
    trade_reliability: float = 70.0
    national_cohesion: float = 50.0

    def add_scar(self, scar: str):
        if scar not in self.environmental_scars:
            self.environmental_scars.append(scar)


@dataclass
class Faction:
    id: str
    name: str
    alignment: str = "neutral"      # "military", "mercantile", "mystical", etc.
    region_ids: list[str] = field(default_factory=list)
    passive_tag: Optional[str] = None   # key into PRESET_PASSIVES
    loyalty_to_nation: float = 50.0
    # Diplomatic memory
    memories: ActorMemory = field(default_factory=ActorMemory)


@dataclass
class GuildTask:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    description: str = ""
    priority: int = 1               # lower = higher priority
    target_node_id: Optional[str] = None
    target_faction_id: Optional[str] = None
    assigned_unit_ids: list[str] = field(default_factory=list)
    status: str = "pending"         # "pending", "active", "completed", "failed"


@dataclass
class UnitSnapshot:
    """Immutable point-in-time record of a unit's key stats — used in recap diffs."""
    unit_class: str
    tier: int
    experience: int

    def to_dict(self) -> dict:
        return {"class": self.unit_class, "tier": self.tier, "experience": self.experience}


@dataclass
class EvolutionRecord:
    """Written when a unit evolves during an offline window."""
    mutation_type: str               # "Class_Evolve", "Race_Mutate", "Hybrid"
    from_class: str
    to_class: str
    absorbed_tags: list[str] = field(default_factory=list)
    unlocked_passives: list[str] = field(default_factory=list)
    triggered_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "mutation_type": self.mutation_type,
            "absorbed_tags": self.absorbed_tags,
            "unlocked_passives": self.unlocked_passives,
        }


# Evolution path table: (race, class, tier) → next class options
EVOLUTION_PATHS: dict[tuple, list[str]] = {
    ("Orc", "Brawler", 1):  ["Berserker", "Shaman"],
    ("Orc", "Berserker", 2): ["Warchief", "Blood Knight"],
    ("Human", "Soldier", 1): ["Knight", "Ranger"],
    ("Human", "Knight", 2):  ["Paladin", "Warlord"],
    ("Undead", "Soldier", 1): ["Death Knight", "Lich Acolyte"],
    ("Elf", "Soldier", 1):   ["Ranger", "Mage"],
    ("Elf", "Mage", 2):      ["Archmage", "Spellblade"],
}

# Stat bonuses applied on class evolution
EVOLUTION_STAT_BONUS: dict[str, dict] = {
    "Berserker":    {"atk": +15, "hp": -10, "spd": +3},
    "Shaman":       {"atk": +5,  "hp": +20, "spd": +0},
    "Warchief":     {"atk": +20, "hp": +30, "spd": +2},
    "Knight":       {"atk": +8,  "hp": +30, "spd": -1},
    "Paladin":      {"atk": +10, "hp": +25, "spd": +0},
    "Warlord":      {"atk": +18, "hp": +20, "spd": +2},
    "Death Knight": {"atk": +12, "hp": +15, "spd": +1},
    "Ranger":       {"atk": +10, "hp": +5,  "spd": +5},
    "Archmage":     {"atk": +25, "hp": -15, "spd": +4},
    "Spellblade":   {"atk": +18, "hp": +5,  "spd": +3},
}


@dataclass
class Unit:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = "Unit"
    owner_id: str = ""
    race: str = "Human"
    unit_class: str = "Soldier"
    tier: int = 1
    hp: int = 100
    atk: int = 10
    spd: int = 10
    special: Optional[str] = None
    experience: int = 0
    evolution_eligible: list[str] = field(default_factory=list)
    unlocked_passives: list[str] = field(default_factory=list)
    current_state: str = "idle"     # "idle", "patrolling", "combat", "escorting"
    assigned_region: Optional[str] = None
    is_player_controlled: bool = False
    is_lord: bool = False           # True = this IS the player's Lord persona
    memories: ActorMemory = field(default_factory=ActorMemory)
    # Recap tracking — reset each chronicle window
    _xp_gained_this_window: int = field(default=0, repr=False)
    _xp_from_recruits: int = field(default=0, repr=False)  # Lord only
    _evolution_this_window: Optional[EvolutionRecord] = field(default=None, repr=False)
    _snapshot_start: Optional[UnitSnapshot] = field(default=None, repr=False)

    def take_snapshot(self):
        """Call at the start of each chronicle window to record baseline."""
        self._snapshot_start = UnitSnapshot(self.unit_class, self.tier, self.experience)
        self._xp_gained_this_window = 0
        self._xp_from_recruits = 0
        self._evolution_this_window = None

    def gain_xp(self, amount: int, from_recruit: bool = False):
        self.experience += amount
        self._xp_gained_this_window += amount
        if from_recruit:
            self._xp_from_recruits += amount

    def check_evolution(self, region_magic_level: float = 0.0) -> Optional[EvolutionRecord]:
        """
        Check if this unit qualifies for evolution and apply it if so.
        region_magic_level (0–100) biases toward magical evolution paths.
        Returns an EvolutionRecord if evolution fired, else None.
        """
        threshold = self.tier * 500
        if self.experience < threshold:
            return None

        key = (self.race, self.unit_class, self.tier)
        options = EVOLUTION_PATHS.get(key, [])
        if not options:
            return None

        # Magic-biased path selection
        if region_magic_level > 60 and len(options) > 1:
            chosen = options[-1]   # last option tends to be magical
        else:
            chosen = options[0]

        old_class = self.unit_class
        self.unit_class = chosen
        self.tier += 1
        self.experience = self.experience - threshold   # carry-over XP

        # Apply stat bonuses
        bonus = EVOLUTION_STAT_BONUS.get(chosen, {})
        self.atk = max(1, self.atk + bonus.get("atk", 0))
        self.hp  = max(10, self.hp  + bonus.get("hp",  0))
        self.spd = max(1, self.spd + bonus.get("spd",  0))

        # Unlock a passive from the new class
        new_passive = f"{chosen.replace(' ', '_')}_Passive"
        if new_passive not in self.unlocked_passives:
            self.unlocked_passives.append(new_passive)

        record = EvolutionRecord(
            mutation_type="Class_Evolve",
            from_class=old_class,
            to_class=chosen,
            absorbed_tags=[self.race, old_class],
            unlocked_passives=[new_passive],
        )
        self._evolution_this_window = record
        return record

    def to_echo_unit_dict(self) -> dict:
        """Convert to the dict format Echo_battle.py expects."""
        return {
            "name": self.name,
            "hp": self.hp,
            "atk": self.atk,
            "spd": self.spd,
            "special": self.special or "none",
        }

    def to_recap_dict(self) -> dict:
        """Full per-unit block matching the 5-min recap JSON contract."""
        prev = self._snapshot_start or UnitSnapshot(self.unit_class, self.tier, self.experience)
        curr = UnitSnapshot(self.unit_class, self.tier, self.experience)
        evolved = self._evolution_this_window is not None

        base = {
            "unit_id": self.id,
            "name": self.name,
            "is_lord": self.is_lord,
            "previous_state": prev.to_dict(),
            "current_state": curr.to_dict(),
            "evolution_triggered": evolved,
        }
        if evolved and self._evolution_this_window:
            base["evolution_details"] = self._evolution_this_window.to_dict()
        if self.is_lord and self._xp_from_recruits > 0:
            base["xp_gained_from_recruits"] = self._xp_from_recruits
        return base


@dataclass
class Lord:
    id: str
    name: str
    owner_player_id: str
    bloodline_passive: Optional[str] = None   # key into PRESET_PASSIVES
    standing_orders: StandingOrders = field(default_factory=StandingOrders)
    bonded_unit_ids: list[str] = field(default_factory=list)
    current_node_id: Optional[str] = None


@dataclass
class Player:
    id: str
    name: str
    lord_id: Optional[str] = None
    guild_id: Optional[str] = None
    unit_ids: list[str] = field(default_factory=list)
    last_login: float = field(default_factory=time.time)
    last_chronicle_tick: float = field(default_factory=time.time)


@dataclass
class Guild:
    id: str
    name: str
    master_player_id: str
    officer_player_ids: list[str] = field(default_factory=list)
    member_player_ids: list[str] = field(default_factory=list)
    task_queue: list[GuildTask] = field(default_factory=list)
    doctrine_passive: Optional[str] = None   # key into PRESET_PASSIVES
    controlled_node_ids: list[str] = field(default_factory=list)

    def top_task(self) -> Optional[GuildTask]:
        pending = [t for t in self.task_queue if t.status == "pending"]
        if not pending:
            return None
        return sorted(pending, key=lambda t: t.priority)[0]


# ---------------------------------------------------------------------------
# Chronicle (offline recap)
# ---------------------------------------------------------------------------

@dataclass
class OfflineChronicle:
    player_id: str
    from_time: float
    to_time: float
    events: list[WorldEvent] = field(default_factory=list)

    def war_bulletin(self) -> list[str]:
        """Top 5 most significant events as readable headlines."""
        return [e.to_headline() for e in self.events[:5]]

    def ledger(self) -> dict:
        """Net resource/state changes across all events."""
        totals: dict = {}
        for ev in self.events:
            for k, v in ev.resources_delta.items():
                totals[k] = totals.get(k, 0) + v
        return totals

    def critical_actions(self) -> list[WorldEvent]:
        """Events that require immediate player decision."""
        urgent_types = {EventType.NODE_ATTACK, EventType.RIVAL_INCURSION,
                        EventType.CORRUPTION_SPIKE}
        return [e for e in self.events if e.event_type in urgent_types]

    def causation_notes(self) -> list[str]:
        """Teaching layer — explains WHY things happened."""
        notes = []
        for ev in self.events:
            if ev.narrative:
                notes.append(ev.narrative)
        return notes[:10]

    def to_dict(self) -> dict:
        """
        Legacy recap format (used by WorldState.get_chronicle).
        For the full 5-minrecap contract use chronicle_engine.close_chronicle_window().
        """
        absent_minutes = round((self.to_time - self.from_time) / 60, 1)
        return {
            "player_id": self.player_id,
            "absent_minutes": absent_minutes,
            "war_bulletin": self.war_bulletin(),
            "ledger": self.ledger(),
            "critical_actions": [
                {"type": e.event_type.value, "node": e.node_id, "summary": e.narrative}
                for e in self.critical_actions()
            ],
            "causation_notes": self.causation_notes(),
            "total_events": len(self.events),
        }


# ---------------------------------------------------------------------------
# World state container
# ---------------------------------------------------------------------------

class WorldState:
    """In-memory world state. Swap the dicts for DB queries when ready."""

    def __init__(self):
        self.players: dict[str, Player] = {}
        self.lords: dict[str, Lord] = {}
        self.units: dict[str, Unit] = {}
        self.guilds: dict[str, Guild] = {}
        self.factions: dict[str, Faction] = {}
        self.nodes: dict[str, Node] = {}
        self.regions: dict[str, Region] = {}
        self.relationships: list[Relationship] = []
        self.event_log: list[WorldEvent] = []
        self.tick_count: int = 0

    def get_node(self, node_id: str) -> Optional[Node]:
        return self.nodes.get(node_id)

    def log_event(self, event: WorldEvent):
        self.event_log.append(event)

    def events_since(self, timestamp: float) -> list[WorldEvent]:
        return [e for e in self.event_log if e.timestamp >= timestamp]

    def get_chronicle(self, player_id: str) -> OfflineChronicle:
        player = self.players.get(player_id)
        if not player:
            return OfflineChronicle(player_id, time.time(), time.time())
        events = self.events_since(player.last_chronicle_tick)
        chronicle = OfflineChronicle(
            player_id=player_id,
            from_time=player.last_chronicle_tick,
            to_time=time.time(),
            events=events,
        )
        player.last_chronicle_tick = time.time()
        return chronicle

    def add_relationship(self, rel: Relationship):
        # Replace any existing tag between same pair
        self.relationships = [
            r for r in self.relationships
            if not (r.source_id == rel.source_id and r.target_id == rel.target_id
                    and r.tag == rel.tag)
        ]
        self.relationships.append(rel)

    def decay_relationships(self):
        for rel in self.relationships:
            rel.apply_decay()
        self.relationships = [r for r in self.relationships if not r.is_expired()]

    def seed_demo(self):
        """Populate a minimal one-region world for development/testing."""
        import uuid

        # Region
        r = Region(id="region_vale", name="Ashenvale")
        self.regions[r.id] = r

        # Nodes
        nodes_data = [
            ("node_northwatch", "Northwatch", 65, 45, 60, 15),
            ("node_ashen_pass", "Ashen Pass", 35, 30, 40, 55),
            ("node_ironfeld",   "Ironfeld",   55, 70, 65, 20),
            ("node_east_mire",  "East Mire",  40, 25, 35, 72),
        ]
        for nid, nname, sec, pro, loy, cor in nodes_data:
            n = Node(id=nid, name=nname, security=sec, prosperity=pro,
                     loyalty=loy, corruption=cor)
            self.nodes[nid] = n
            r.node_ids.append(nid)

        # Factions
        f1 = Faction("faction_marshbinder", "Marshbinders", "military",
                     passive_tag="Fortress")
        f2 = Faction("faction_fen_traders", "Fen Traders", "mercantile",
                     passive_tag="Trade")
        f3 = Faction("faction_spirit_weavers", "Spirit Weavers", "mystical",
                     passive_tag="Spirit")
        for f in [f1, f2, f3]:
            self.factions[f.id] = f

        # Player, lord, guild
        p = Player(id="player_01", name="Lord Vayne")
        lord = Lord(id="lord_01", name="Lord Vayne", owner_player_id="player_01",
                    bloodline_passive="Fortress",
                    current_node_id="node_northwatch")
        lord.standing_orders = StandingOrders(
            border=BorderDoctrine.CHALLENGE,
            patrol=PatrolDoctrine.DEFEND_ROADS,
            logistics=LogisticsDoctrine.SAFE_ROUTES,
            casualty=CasualtyDoctrine.PRESERVE_VETERANS,
        )
        p.lord_id = lord.id

        # Units — recruits first, then the Lord's own unit entry
        u1 = Unit(id="unit_001", name="Tankor", owner_id="player_01",
                  race="Human", unit_class="Knight", tier=1,
                  hp=145, atk=12, spd=4, special="shield",
                  current_state="patrolling", assigned_region="region_vale")
        u2 = Unit(id="unit_002", name="DPSor", owner_id="player_01",
                  race="Human", unit_class="Soldier", tier=1,
                  hp=74, atk=46, spd=11, special="fire",
                  current_state="patrolling", assigned_region="region_vale")
        # Lord's own unit entry — is_lord=True allows chronicle to push XP to it
        lord_unit = Unit(
            id="lord_01",                 # matches lord.id by convention
            name="Lord Vayne",
            owner_id="player_01",
            race="Human", unit_class="Warlord", tier=3,
            hp=220, atk=28, spd=9, special="shield",
            is_lord=True,
            current_state="idle",
            assigned_region="region_vale",
        )
        for u in [u1, u2, lord_unit]:
            self.units[u.id] = u
            p.unit_ids.append(u.id)

        guild = Guild(id="guild_01", name="Order of the Forge",
                      master_player_id="player_01",
                      doctrine_passive="Oathbound",
                      controlled_node_ids=["node_northwatch"])
        guild.task_queue = [
            GuildTask(description="Defend Northwatch", priority=1,
                      target_node_id="node_northwatch"),
            GuildTask(description="Escort iron caravan to Ironfeld", priority=2,
                      target_node_id="node_ironfeld"),
            GuildTask(description="Recruit Marshbinders", priority=3,
                      target_faction_id="faction_marshbinder"),
        ]
        p.guild_id = guild.id

        self.players[p.id] = p
        self.lords[lord.id] = lord
        self.guilds[guild.id] = guild

        return self
