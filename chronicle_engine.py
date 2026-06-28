"""
EchoForge Chronicle Engine — Milestone 5
Generates the 5-minute Strategic Recap payload matching the JSON contract:

{
  "player_id":        str,
  "recap_timestamp":  float,
  "world_node_id":    str,
  "summary": {
    "duration_minutes":   float,
    "actions_executed":   [str],
    "resources_gained":   {str: int}
  },
  "unit_updates": [
    {
      "unit_id":             str,
      "name":                str,
      "is_lord":             bool,
      "previous_state":      {"class": str, "tier": int, "experience": int},
      "current_state":       {"class": str, "tier": int, "experience": int},
      "evolution_triggered": bool,
      "evolution_details":   {...}   # only when evolution_triggered
      "xp_gained_from_recruits": int  # Lord only
    }
  ],
  "notable_events": [
    {"timestamp": float, "event_type": str, "narrative": str}
  ]
}

Responsibilities:
  - Open and close chronicle windows (snapshot → recap → flush)
  - Aggregate WorldEvents into the contract shape
  - Push XP from recruits to the owning Lord
  - Trigger unit evolution checks at window close
  - Return a clean dict — no Flask, no DB, no side effects beyond world_db mutation
"""

import time
from typing import Optional

from world_model import (
    WorldState, WorldEvent, EventType, Unit, Player, Lord,
    UnitSnapshot, EvolutionRecord,
)
from server_profiles import ServerProfile, get_profile


# ---------------------------------------------------------------------------
# Window management
# ---------------------------------------------------------------------------

def open_chronicle_window(player_id: str, world_db: WorldState):
    """
    Call when a player logs out (or when the chronicle tick fires for offline players).
    Takes a snapshot of every unit they own so we can diff on close.
    """
    player = world_db.players.get(player_id)
    if not player:
        return

    for uid in player.unit_ids:
        u = world_db.units.get(uid)
        if u:
            u.take_snapshot()

    # Also snapshot the Lord unit if it exists
    if player.lord_id:
        lord_unit = _find_lord_unit(player.lord_id, world_db)
        if lord_unit:
            lord_unit.take_snapshot()


def close_chronicle_window(
    player_id: str,
    world_db: WorldState,
    profile: Optional[ServerProfile] = None,
) -> dict:
    """
    Call at login or on the 5-minute chronicle tick.
    Performs evolution checks, propagates XP to Lord, builds and returns the
    full recap dict matching the 5-minrecap JSON contract.
    Marks the player's chronicle window as consumed.
    """
    if profile is None:
        profile = get_profile("baseline")

    player = world_db.players.get(player_id)
    if not player:
        return _empty_recap(player_id)

    now = time.time()
    window_start = player.last_chronicle_tick
    window_events = world_db.events_since(window_start)

    # 1. Find units and Lord unit
    recruit_units: list[Unit] = []
    lord_unit: Optional[Unit] = None

    for uid in player.unit_ids:
        u = world_db.units.get(uid)
        if u:
            if u.is_lord:
                lord_unit = u
            else:
                recruit_units.append(u)

    # Also check for lord_id → lord unit
    if lord_unit is None and player.lord_id:
        lord_unit = _find_lord_unit(player.lord_id, world_db)

    # 2. Resolve evolution for each recruit
    #    evolution_threshold is scaled by the server profile
    region_magic = profile.magic_saturation
    for u in recruit_units:
        # Scale the effective experience for threshold check
        # (we do this by temporarily adjusting a local copy of the threshold)
        raw_threshold = u.tier * 500
        effective_threshold = int(raw_threshold * profile.evolution_threshold_multiplier)
        if u.experience >= effective_threshold:
            # Temporarily lower the internal threshold so check_evolution fires
            saved_xp = u.experience
            u.experience = raw_threshold  # trick: make it look like it hit the real threshold
            u.check_evolution(region_magic_level=region_magic)
            if u._evolution_this_window is None:
                u.experience = saved_xp   # restore if nothing fired

    # 3. Push XP from recruits to Lord (deferred-agency mechanic)
    total_recruit_xp = sum(u._xp_gained_this_window for u in recruit_units)
    lord_share = int(total_recruit_xp * 0.1)   # Lord gets 10% of recruit XP
    if lord_unit and lord_share > 0:
        lord_unit.gain_xp(lord_share, from_recruit=True)

    # 4. Build unit_updates list
    all_units_for_recap = recruit_units + ([lord_unit] if lord_unit else [])
    unit_updates = [u.to_recap_dict() for u in all_units_for_recap]

    # 5. Aggregate resource gains from event log
    resources_gained: dict = {}
    actions_executed: set[str] = set()

    for ev in window_events:
        for k, v in ev.resources_delta.items():
            if v > 0:
                resources_gained[k] = resources_gained.get(k, 0) + v
        _infer_actions(ev, actions_executed)

    # 6. Notable events — combat victories, evolutions, faction recruitments, crises
    notable = _select_notable_events(window_events)

    # 7. Figure out primary node (Lord's location, else first controlled node)
    node_id = ""
    if player.lord_id:
        lord = world_db.lords.get(player.lord_id)
        if lord:
            node_id = lord.current_node_id or ""
    if not node_id and player.guild_id:
        guild = world_db.guilds.get(player.guild_id)
        if guild and guild.controlled_node_ids:
            node_id = guild.controlled_node_ids[0]

    duration_minutes = round((now - window_start) / 60, 1)

    # 8. Mark window consumed
    player.last_chronicle_tick = now

    return {
        "player_id": player_id,
        "recap_timestamp": int(now),
        "world_node_id": node_id,
        "summary": {
            "duration_minutes": duration_minutes,
            "actions_executed": sorted(actions_executed),
            "resources_gained": resources_gained,
        },
        "unit_updates": unit_updates,
        "notable_events": notable,
    }


# ---------------------------------------------------------------------------
# Offline chronicle (login recap alias — matches existing WorldState.get_chronicle)
# ---------------------------------------------------------------------------

def generate_login_recap(
    player_id: str,
    world_db: WorldState,
    profile: Optional[ServerProfile] = None,
) -> dict:
    """
    Full login recap. Opens a window if one isn't open, then closes it.
    This is what the /chronicle/<player_id> endpoint calls.
    """
    player = world_db.players.get(player_id)
    if not player:
        return _empty_recap(player_id)

    # Snapshot if no snapshot exists yet (e.g. first login)
    all_units = [world_db.units.get(uid) for uid in player.unit_ids if uid in world_db.units]
    needs_snapshot = any(u._snapshot_start is None for u in all_units if u)
    if needs_snapshot:
        open_chronicle_window(player_id, world_db)

    return close_chronicle_window(player_id, world_db, profile)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_lord_unit(lord_id: str, world_db: WorldState) -> Optional[Unit]:
    """The Lord's Unit entry uses the lord_id as its id by convention."""
    u = world_db.units.get(lord_id)
    if u and u.is_lord:
        return u
    # Fallback: search
    for u in world_db.units.values():
        if u.is_lord and u.owner_id in [
            p.id for p in world_db.players.values() if p.lord_id == lord_id
        ]:
            return u
    return None


def _infer_actions(ev: WorldEvent, actions: set[str]):
    """Map event types to human-readable action strings."""
    mapping = {
        EventType.COMBAT:            "combat",
        EventType.PATROL_ENCOUNTER:  "patrolling",
        EventType.CARAVAN_SUCCESS:   "caravan_escort",
        EventType.CARAVAN_LOSS:      "caravan_loss",
        EventType.NODE_ATTACK:       "node_defense",
        EventType.NODE_DEFENSE:      "node_defense",
        EventType.FACTION_RECRUITMENT: "diplomacy",
        EventType.CORRUPTION_SPIKE:  "crisis_response",
        EventType.RIVAL_INCURSION:   "border_conflict",
        EventType.UNIT_EVOLVED:      "unit_evolved",
        EventType.VENGEANCE_TRIGGERED: "vengeance_claim",
    }
    label = mapping.get(ev.event_type)
    if label:
        actions.add(label)

    # Also infer from outcome strings
    if ev.outcome in ("skirmish", "patrol_encounter"):
        actions.add("patrolling")
    if ev.outcome in ("pve_skirmish", "pve_victory"):
        actions.add("pve_skirmish")


def _select_notable_events(events: list[WorldEvent]) -> list[dict]:
    """
    Pick the most player-facing events for the notable_events array.
    Priority: evolutions > combat victories > crises > caravan results > patrol
    Capped at 10 entries.
    """
    priority_order = [
        EventType.UNIT_EVOLVED,
        EventType.FACTION_RECRUITMENT,
        EventType.NODE_ATTACK,
        EventType.RIVAL_INCURSION,
        EventType.CORRUPTION_SPIKE,
        EventType.COMBAT,
        EventType.VENGEANCE_TRIGGERED,
        EventType.CARAVAN_LOSS,
        EventType.CARAVAN_SUCCESS,
        EventType.PATROL_ENCOUNTER,
    ]

    def priority(ev: WorldEvent) -> int:
        try:
            return priority_order.index(ev.event_type)
        except ValueError:
            return 99

    sorted_events = sorted(events, key=priority)[:10]

    return [
        {
            "timestamp": int(ev.timestamp),
            "event_type": ev.event_type.value,
            "narrative": ev.narrative or f"{ev.event_type.value} at {ev.node_id}",
        }
        for ev in sorted_events
    ]


def _empty_recap(player_id: str) -> dict:
    return {
        "player_id": player_id,
        "recap_timestamp": int(time.time()),
        "world_node_id": "",
        "summary": {
            "duration_minutes": 0.0,
            "actions_executed": [],
            "resources_gained": {},
        },
        "unit_updates": [],
        "notable_events": [],
    }
