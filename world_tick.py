"""
EchoForge World Tick Engine — Milestone 3
Drives the persistent offline world simulation.

Tick layers (all run in a background thread):
  • World tick  — every 60 seconds (real-time) or 1 simulated tick in fast-forward
  • Chronicle tick — every 5 minutes: bundles events into offline recap payloads

Call run_tick_loop() to start the background thread.
Call fast_forward(n) in tests to simulate n world ticks instantly.
"""

import random
import threading
import time
import logging
from typing import Optional

from world_model import (
    WorldState, WorldEvent, EventType, Node, Unit,
    PatrolDoctrine, LogisticsDoctrine, BorderDoctrine, CasualtyDoctrine,
    PassiveTag, PRESET_PASSIVES,
)
from consequence_adapter import (
    BattleResult, apply_battle_result, apply_caravan_result
)
from server_profiles import ServerProfile, get_profile

# Import the real battle engine
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from echo_battle import EchoUnit, Legion, resolve_combat

logger = logging.getLogger("echoforge.tick")
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s")

WORLD_TICK_SECONDS = 60     # real seconds per world tick (set to 1 for dev)
CHRONICLE_TICK_INTERVAL = 5  # world ticks between chronicle snapshots


# ---------------------------------------------------------------------------
# Standing orders resolver
# ---------------------------------------------------------------------------

def _resolve_patrol(node: Node, units: list[Unit], world_db: WorldState,
                    doctrine: PatrolDoctrine) -> Optional[WorldEvent]:
    """Evaluate patrol doctrine for units assigned to a node."""
    if not units:
        return None

    # Base threat reduction from having active patrols
    patrol_strength = sum(u.atk * u.spd for u in units) / 1000

    if doctrine == PatrolDoctrine.SUPPRESS_MONSTERS:
        # Reduce threat pressure; small chance of a patrol encounter event
        reduction = patrol_strength * 8
        node.threat_pressure = max(0, node.threat_pressure - reduction)
        node.security = min(100, node.security + patrol_strength * 3)

        if random.random() < 0.15 and node.threat_pressure > 20:
            # Patrol ran into something
            event = WorldEvent(
                node_id=node.id,
                event_type=EventType.PATROL_ENCOUNTER,
                timestamp=time.time(),
                outcome="skirmish",
                narrative=(f"Patrol at {node.name} clashed with local threats. "
                           f"Threat reduced by {reduction:.1f}."),
                resources_delta={"threat": -int(reduction)},
            )
            world_db.log_event(event)
            return event

    elif doctrine == PatrolDoctrine.DEFEND_ROADS:
        node.security = min(100, node.security + patrol_strength * 4)

    elif doctrine == PatrolDoctrine.PUSH_FRONTIER:
        # Aggressive — raises threat on neighbors, costs loyalty
        node.threat_pressure = min(100, node.threat_pressure + 2)
        node.loyalty = max(0, node.loyalty - 1)
        node.security = min(100, node.security + patrol_strength * 2)

    elif doctrine == PatrolDoctrine.HUNT_SCOUTS:
        # Reduces corruption (disrupts spy networks)
        node.corruption = max(0, node.corruption - patrol_strength * 3)

    return None


def _resolve_logistics(node: Node, doctrine: LogisticsDoctrine,
                        world_db: WorldState) -> Optional[WorldEvent]:
    """Simulate caravan movement based on logistics doctrine."""
    # Only run occasionally
    if random.random() > 0.3:
        return None

    nodes = list(world_db.nodes.values())
    if len(nodes) < 2:
        return None

    dest = random.choice([n for n in nodes if n.id != node.id])

    # Risk of loss based on threat pressure and doctrine
    base_risk = node.threat_pressure / 200   # 0.0–0.5

    if doctrine == LogisticsDoctrine.SAFE_ROUTES:
        risk = base_risk * 0.5
        amount = 30
    elif doctrine == LogisticsDoctrine.FAST_ROUTES:
        risk = base_risk * 0.8
        amount = 50
    elif doctrine == LogisticsDoctrine.HIDDEN_ROUTES:
        risk = base_risk * 0.3
        amount = 20
    elif doctrine == LogisticsDoctrine.HEAVY_CONVOYS:
        risk = base_risk * 0.4
        amount = 80
    else:  # LIGHT_SKIRMISH
        risk = base_risk * 1.2
        amount = 15

    success = random.random() > risk
    return apply_caravan_result(success, node.id, dest.id, "iron", amount, world_db)


def _resolve_border(node: Node, doctrine: BorderDoctrine,
                    world_db: WorldState) -> Optional[WorldEvent]:
    """Evaluate border doctrine — chance of rival incursion being deflected."""
    if node.threat_pressure < 30:
        return None
    if random.random() > 0.2:
        return None

    if doctrine in (BorderDoctrine.KILL, BorderDoctrine.EXPEL):
        # Strong deterrence — reduce threat but raise tension
        node.threat_pressure = max(0, node.threat_pressure - 8)
        event = WorldEvent(
            node_id=node.id,
            event_type=EventType.RIVAL_INCURSION,
            timestamp=time.time(),
            outcome="repelled",
            narrative=(f"Border force at {node.name} repelled an incursion. "
                       f"Threat pressure eased."),
            resources_delta={"threat": -8},
        )
        world_db.log_event(event)
        return event

    elif doctrine == BorderDoctrine.IGNORE:
        # Threat bleeds in uncontested
        node.threat_pressure = min(100, node.threat_pressure + 5)
        node.security = max(0, node.security - 3)

    return None


# ---------------------------------------------------------------------------
# Passive tag application
# ---------------------------------------------------------------------------

def _apply_passive_tags(node: Node, passive_tags: list[PassiveTag]):
    for tag in passive_tags:
        node.apply_passive(tag)


def _collect_node_passives(node: Node, world_db: WorldState) -> list[PassiveTag]:
    """Gather all passives that apply to this node from guild/faction/lord."""
    passives = []

    # Guild doctrine passive
    for guild in world_db.guilds.values():
        if node.id in guild.controlled_node_ids and guild.doctrine_passive:
            p = PRESET_PASSIVES.get(guild.doctrine_passive)
            if p:
                passives.append(p)

    # Controlling faction passive
    if node.controlling_faction:
        faction = world_db.factions.get(node.controlling_faction)
        if faction and faction.passive_tag:
            p = PRESET_PASSIVES.get(faction.passive_tag)
            if p:
                passives.append(p)

    # Lord bloodline passive (if lord is present at this node)
    for lord in world_db.lords.values():
        if lord.current_node_id == node.id and lord.bloodline_passive:
            p = PRESET_PASSIVES.get(lord.bloodline_passive)
            if p:
                passives.append(p)

    return passives


# ---------------------------------------------------------------------------
# Corruption / ecology drift
# ---------------------------------------------------------------------------

def _apply_world_drift(node: Node, profile: ServerProfile):
    """Natural drift each tick — corruption grows without active management."""
    cr = profile.corruption_growth_rate
    sd = profile.security_decay_rate

    if node.corruption < 80:
        node.corruption = min(100, node.corruption + random.uniform(0, 0.8) * cr)

    if node.prosperity > 75:
        node.ecological_stability = max(0, node.ecological_stability - 0.5)

    node.security = max(0, node.security - random.uniform(0, 0.3) * sd)
    node.loyalty += (50 - node.loyalty) * 0.01


# ---------------------------------------------------------------------------
# Auto-combat: high-threat nodes trigger a simulated defence battle
# ---------------------------------------------------------------------------

def _maybe_trigger_combat(
    node: Node, world_db: WorldState, profile: ServerProfile
) -> Optional[WorldEvent]:
    """If threat is critical, run a real Echo_battle.py combat to resolve it."""
    threat_roll = profile.threat_growth_rate
    if node.threat_pressure < 75:
        return None
    if random.random() > 0.25 * threat_roll:
        return None

    defenders = [
        u for u in world_db.units.values()
        if u.current_state in ("patrolling", "idle")
        and u.assigned_region in (node.id, None)
    ]

    if not defenders:
        node.security = max(0, node.security - 15)
        event = WorldEvent(
            node_id=node.id,
            event_type=EventType.NODE_ATTACK,
            timestamp=time.time(),
            outcome="uncontested",
            narrative=(f"{node.name} was raided while undefended. "
                       f"Security critically low."),
            resources_delta={"security": -15, "supply": -10},
        )
        world_db.log_event(event)
        return event

    def_echo_units = [
        EchoUnit(u.name, u.hp, u.atk, u.spd, u.special or "none")
        for u in defenders[:3]
    ]
    def_legion = Legion(def_echo_units)

    threat_power = node.threat_pressure / 10
    atk_units = [
        EchoUnit(f"Raider_{i+1}",
                 hp=int((80 + threat_power * 5) * profile.enemy_hp_multiplier),
                 atk=int((15 + threat_power * 2) * profile.enemy_atk_multiplier),
                 spd=random.randint(8, 14),
                 special=random.choice(["fire", "swarm", None]))
        for i in range(min(len(defenders), 3))
    ]
    atk_legion = Legion(atk_units)

    winner, log = resolve_combat(atk_legion, def_legion)

    # Grant XP to defenders scaled by profile
    base_xp = 80 if winner == 2 else 30
    for u in defenders[:3]:
        u.gain_xp(int(base_xp * profile.xp_multiplier))

    result = BattleResult.from_resolve_combat(
        winner=winner,
        log=log,
        attacker_id="threat_force",
        defender_id="player_forces",
        node_id=node.id,
        defender_unit_ids=[u.id for u in defenders[:3]],
    )
    return apply_battle_result(result, world_db)


# ---------------------------------------------------------------------------
# Guild task resolution
# ---------------------------------------------------------------------------

def _resolve_guild_tasks(world_db: WorldState):
    """Process the top guild task each tick — simple progress model."""
    for guild in world_db.guilds.values():
        task = guild.top_task()
        if not task:
            continue

        task.status = "active"
        node = world_db.get_node(task.target_node_id) if task.target_node_id else None

        if "Defend" in task.description and node:
            # Boost security on the target node
            node.security = min(100, node.security + 5)
            node.loyalty = min(100, node.loyalty + 1)

        elif "Escort" in task.description or "caravan" in task.description.lower():
            if node:
                _resolve_logistics(node, LogisticsDoctrine.HEAVY_CONVOYS, world_db)

        elif "Recruit" in task.description and task.target_faction_id:
            faction = world_db.factions.get(task.target_faction_id)
            if faction:
                faction.loyalty_to_nation = min(100, faction.loyalty_to_nation + 5)
                # Small chance recruitment completes
                if faction.loyalty_to_nation >= 75 and random.random() < 0.3:
                    task.status = "completed"
                    event = WorldEvent(
                        node_id=task.target_node_id or "",
                        event_type=EventType.FACTION_RECRUITMENT,
                        timestamp=time.time(),
                        outcome="success",
                        narrative=(f"{faction.name} joined the national cause "
                                   f"through {guild.name}'s diplomatic effort."),
                        resources_delta={"cohesion": +10},
                    )
                    world_db.log_event(event)


# ---------------------------------------------------------------------------
# Corruption spike check
# ---------------------------------------------------------------------------

def _check_corruption_spikes(world_db: WorldState):
    for node in world_db.nodes.values():
        if node.corruption >= 70 and random.random() < 0.15:
            node.loyalty = max(0, node.loyalty - 8)
            node.security = max(0, node.security - 5)
            event = WorldEvent(
                node_id=node.id,
                event_type=EventType.CORRUPTION_SPIKE,
                timestamp=time.time(),
                outcome="destabilized",
                narrative=(f"Corruption in {node.name} reached critical levels. "
                           f"Loyalty and security have fallen."),
                resources_delta={"loyalty": -8, "security": -5},
            )
            world_db.log_event(event)


# ---------------------------------------------------------------------------
# Main world tick function
# ---------------------------------------------------------------------------

def run_world_tick(world_db: WorldState, profile: Optional[ServerProfile] = None):
    """
    Single execution of the 60-second world tick.
    Processes: passives → drift → patrol → logistics → border → combat → guild tasks → corruption
    Profile modifies all tick math — pass get_profile("crucible") etc.
    """
    if profile is None:
        profile = get_profile("baseline")

    world_db.tick_count += 1
    logger.info(f"World tick #{world_db.tick_count} [{profile.id}]")

    for node in world_db.nodes.values():
        passives = _collect_node_passives(node, world_db)
        _apply_passive_tags(node, passives)
        _apply_world_drift(node, profile)

        assigned_units = [
            u for u in world_db.units.values()
            if u.current_state == "patrolling"
        ]

        patrol_doc = PatrolDoctrine.DEFEND_ROADS
        border_doc = BorderDoctrine.CHALLENGE
        logistics_doc = LogisticsDoctrine.SAFE_ROUTES

        for guild in world_db.guilds.values():
            if node.id in guild.controlled_node_ids:
                for lord in world_db.lords.values():
                    if lord.current_node_id == node.id:
                        patrol_doc = lord.standing_orders.patrol
                        border_doc = lord.standing_orders.border
                        logistics_doc = lord.standing_orders.logistics

        _resolve_patrol(node, assigned_units, world_db, patrol_doc)
        _resolve_logistics(node, logistics_doc, world_db)
        _resolve_border(node, border_doc, world_db)
        _maybe_trigger_combat(node, world_db, profile)

    _resolve_guild_tasks(world_db)
    _check_corruption_spikes(world_db)
    world_db.decay_relationships()


# ---------------------------------------------------------------------------
# Chronicle tick (every 5 world ticks = 5 minutes real-time)
# ---------------------------------------------------------------------------

def run_chronicle_tick(world_db: WorldState):
    """Bundle recent events into player chronicle payloads."""
    logger.info("Chronicle tick — bundling offline recaps")
    for player_id in list(world_db.players.keys()):
        # Events are already logged; chronicle is generated on demand at login
        # Here we just confirm the window is bookmarked
        pass   # Full recap generated by world_db.get_chronicle(player_id)


# ---------------------------------------------------------------------------
# Background tick loop
# ---------------------------------------------------------------------------

_stop_event = threading.Event()


def run_tick_loop(world_db: WorldState, tick_seconds: int = WORLD_TICK_SECONDS):
    """Run world + chronicle ticks in a background daemon thread."""
    _stop_event.clear()

    def _loop():
        tick_num = 0
        while not _stop_event.is_set():
            run_world_tick(world_db)
            tick_num += 1
            if tick_num % CHRONICLE_TICK_INTERVAL == 0:
                run_chronicle_tick(world_db)
            _stop_event.wait(tick_seconds)

    t = threading.Thread(target=_loop, daemon=True, name="WorldTickThread")
    t.start()
    logger.info(f"World tick loop started (every {tick_seconds}s real-time).")
    return t


def stop_tick_loop():
    _stop_event.set()


# ---------------------------------------------------------------------------
# Fast-forward (for tests and dev)
# ---------------------------------------------------------------------------

def fast_forward(world_db: WorldState, n_ticks: int, profile: Optional[ServerProfile] = None):
    """Run n_ticks world ticks synchronously — useful for testing."""
    if profile is None:
        profile = get_profile("baseline")
    for i in range(n_ticks):
        run_world_tick(world_db, profile)
        if (i + 1) % CHRONICLE_TICK_INTERVAL == 0:
            run_chronicle_tick(world_db)
    logger.info(f"Fast-forwarded {n_ticks} world ticks [{profile.id}].")
