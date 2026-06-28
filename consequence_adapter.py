"""
EchoForge Consequence Adapter — Milestone 2 bridge
Takes Echo_battle.py resolve_combat() output and writes it to WorldState.
This is the critical link between the combat engine and the persistent world.
"""

import time
import uuid
from dataclasses import dataclass, field
from typing import Optional

from world_model import (
    WorldState, WorldEvent, EventType, Relationship, RelationshipTag,
    ActorMemory, Unit
)


# ---------------------------------------------------------------------------
# Structured battle result (replaces the loose tuple from resolve_combat)
# ---------------------------------------------------------------------------

@dataclass
class BattleResult:
    winner: int                         # 1 = legion_a, 2 = legion_b
    log: list[str]
    attacker_id: str = ""
    defender_id: str = ""
    node_id: str = ""
    attacker_unit_ids: list[str] = field(default_factory=list)
    defender_unit_ids: list[str] = field(default_factory=list)
    survivor_unit_ids: list[str] = field(default_factory=list)
    casualty_unit_ids: list[str] = field(default_factory=list)
    # Derived metrics (populated by from_resolve_combat)
    attacker_casualties: int = 0
    defender_casualties: int = 0
    defender_margin: float = 0.0        # how decisively the defender held
    duration_turns: int = 0

    @classmethod
    def from_resolve_combat(
        cls,
        winner: int,
        log: list[str],
        attacker_id: str = "",
        defender_id: str = "",
        node_id: str = "",
        attacker_unit_ids: list[str] = None,
        defender_unit_ids: list[str] = None,
    ) -> "BattleResult":
        """Wrap the raw (winner, log) tuple from Echo_battle.resolve_combat()."""
        attacker_unit_ids = attacker_unit_ids or []
        defender_unit_ids = defender_unit_ids or []

        # Estimate casualties from log lines (units whose HP hit 0)
        atk_cas = sum(1 for line in log if "wins" not in line and
                      any(uid in line for uid in attacker_unit_ids))
        def_cas = sum(1 for line in log if "wins" not in line and
                      any(uid in line for uid in defender_unit_ids))

        # Defender margin: how lopsided was it?
        total = atk_cas + def_cas
        margin = (def_cas - atk_cas) / max(total, 1)

        return cls(
            winner=winner,
            log=log,
            attacker_id=attacker_id,
            defender_id=defender_id,
            node_id=node_id,
            attacker_unit_ids=attacker_unit_ids,
            defender_unit_ids=defender_unit_ids,
            attacker_casualties=atk_cas,
            defender_casualties=def_cas,
            defender_margin=margin,
            duration_turns=len(log) // 4,   # rough estimate
        )


# ---------------------------------------------------------------------------
# Main consequence writer
# ---------------------------------------------------------------------------

def apply_battle_result(result: BattleResult, world_db: WorldState) -> WorldEvent:
    """
    Write battle outcome to every layer of world state:
      - Node security / threat_pressure
      - Actor memories (fear, pride, vengeance)
      - Relationship tags (vengeance chain if applicable)
      - World event log (for chronicle)

    Returns the WorldEvent so the caller can inspect or log it.
    """
    node = world_db.get_node(result.node_id)

    # --- 1. Node variables ---
    if node:
        if result.winner == 2:
            # Defender held — security up, threat reduced
            node.security = min(100, node.security + result.defender_margin * 8)
            node.threat_pressure = max(0, node.threat_pressure - result.attacker_casualties * 4)
            node.loyalty = min(100, node.loyalty + 3)
            outcome_str = "victory"
        else:
            # Attacker broke through — security drops, threat grows
            node.security = max(0, node.security - 12)
            node.threat_pressure = min(100, node.threat_pressure + 10)
            node.loyalty = max(0, node.loyalty - 5)
            node.conflict_log.append(f"Breached by {result.attacker_id} at tick {world_db.tick_count}")
            outcome_str = "defeat"
    else:
        outcome_str = "victory" if result.winner == 2 else "defeat"

    # --- 2. Actor memories for surviving units ---
    if result.winner == 2:
        # Defenders survived — pride up, fear down
        for uid in result.defender_unit_ids:
            u = world_db.units.get(uid)
            if u:
                u.memories.pride = min(100, u.memories.pride + 10)
                u.memories.fear = max(0, u.memories.fear - 5)
                u.memories.clamp()
                u.gain_xp(80)
        # Attackers who survived feel fear and vengeance
        for uid in result.attacker_unit_ids:
            u = world_db.units.get(uid)
            if u:
                u.memories.fear = min(100, u.memories.fear + 15)
                u.memories.vengeance = min(100, u.memories.vengeance + 20)
                u.memories.clamp()
    else:
        # Attackers won — pride and XP
        for uid in result.attacker_unit_ids:
            u = world_db.units.get(uid)
            if u:
                u.memories.pride = min(100, u.memories.pride + 12)
                u.memories.fear = max(0, u.memories.fear - 3)
                u.memories.clamp()
                u.gain_xp(100)

    # --- 3. Vengeance chain (defender lost) ---
    if result.winner == 1 and result.defender_id and result.attacker_id:
        _trigger_vengeance(result.attacker_id, result.defender_id,
                           result.node_id, world_db)

    # --- 4. Build and log the WorldEvent ---
    node_name = node.name if node else result.node_id
    if result.winner == 2:
        narrative = f"{node_name} held against a raid by {result.attacker_id or 'unknown forces'}."
    else:
        narrative = (f"{node_name} was breached by {result.attacker_id or 'unknown forces'}. "
                     f"Security has fallen.")

    event = WorldEvent(
        node_id=result.node_id,
        event_type=EventType.COMBAT,
        timestamp=time.time(),
        attacker_id=result.attacker_id,
        defender_id=result.defender_id,
        outcome=outcome_str,
        resources_delta=_estimate_resource_delta(result, outcome_str),
        actors_affected=result.attacker_unit_ids + result.defender_unit_ids,
        narrative=narrative,
    )
    world_db.log_event(event)
    return event


def _trigger_vengeance(
    attacker_id: str,
    victim_id: str,
    node_id: str,
    world_db: WorldState,
):
    """
    Vengeance chain: attacker won, defender lost.
    - Victim gains Vengeance relationship toward attacker.
    - Attacker gains Marked Raider tag in the region.
    - Local merchants increase prices for attacker-aligned actors (narrative only for now).
    - Generates a vengeance world event so it surfaces in the chronicle.
    """
    rel = Relationship(
        source_id=victim_id,
        target_id=attacker_id,
        tag=RelationshipTag.RIVAL,
        strength=70.0,
        cause_event_id="",
        region_scope=node_id,
        decay_rate_per_tick=0.2,    # slow decay — vengeance lingers
        escalation_threshold=90.0,
    )
    world_db.add_relationship(rel)

    # Raise victim's vengeance memory
    victim_unit = world_db.units.get(victim_id)
    if victim_unit:
        victim_unit.memories.vengeance = min(100, victim_unit.memories.vengeance + 35)
        victim_unit.memories.clamp()

    node = world_db.get_node(node_id)
    node_name = node.name if node else node_id

    event = WorldEvent(
        node_id=node_id,
        event_type=EventType.VENGEANCE_TRIGGERED,
        timestamp=time.time(),
        attacker_id=attacker_id,
        defender_id=victim_id,
        outcome="vengeance_pending",
        narrative=(f"Vengeance claimed: {victim_id} has marked {attacker_id} "
                   f"as Rival in {node_name}. Reclaim contracts now available."),
    )
    world_db.log_event(event)


def _estimate_resource_delta(result: BattleResult, outcome: str) -> dict:
    """Rough resource impact for the ledger."""
    if outcome == "victory":
        return {"units_lost": -result.defender_casualties, "security": +5}
    else:
        return {
            "units_lost": -result.defender_casualties,
            "security": -10,
            "supply": -15,
        }


# ---------------------------------------------------------------------------
# Caravan consequence (non-combat world event)
# ---------------------------------------------------------------------------

def apply_caravan_result(
    success: bool,
    node_from: str,
    node_to: str,
    resource: str,
    amount: int,
    world_db: WorldState,
) -> WorldEvent:
    """Write a caravan outcome to world state and event log."""
    node_dest = world_db.get_node(node_to)
    node_src = world_db.get_node(node_from)

    if success:
        if node_dest:
            node_dest.prosperity = min(100, node_dest.prosperity + 4)
            node_dest.supply_health = min(100, node_dest.supply_health + 6)
        narrative = (f"Iron caravan from {node_src.name if node_src else node_from} "
                     f"arrived safely at {node_dest.name if node_dest else node_to}.")
        delta = {resource: amount}
        outcome = "success"
    else:
        if node_src:
            node_src.threat_pressure = min(100, node_src.threat_pressure + 8)
        narrative = (f"Caravan lost in {node_dest.name if node_dest else node_to}. "
                     f"Supply lines threatened.")
        delta = {resource: -amount, "supply": -10}
        outcome = "loss"

    event = WorldEvent(
        node_id=node_to,
        event_type=EventType.CARAVAN_SUCCESS if success else EventType.CARAVAN_LOSS,
        timestamp=time.time(),
        outcome=outcome,
        resources_delta=delta,
        narrative=narrative,
    )
    world_db.log_event(event)
    return event
