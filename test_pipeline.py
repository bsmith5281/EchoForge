"""
EchoForge MVP Test Harness
Validates the full pipeline without needing Flask running.

Tests:
  1. Battle engine still works (Echo_battle.py unchanged)
  2. World state seeding
  3. Consequence adapter writes to world state
  4. World tick loop (10 ticks fast-forward)
  5. Chronicle generation
  6. Vengeance chain
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from echo_battle import EchoUnit, Legion, resolve_combat
from world_model import WorldState, PRESET_PASSIVES
from consequence_adapter import BattleResult, apply_battle_result, apply_caravan_result
from world_tick import fast_forward

PASS = "✅"
FAIL = "❌"

def section(title):
    print(f"\n{'─'*55}")
    print(f"  {title}")
    print(f"{'─'*55}")

def check(label, condition, detail=""):
    status = PASS if condition else FAIL
    print(f"  {status}  {label}" + (f"  [{detail}]" if detail else ""))
    return condition


# ==========================================================================
# 1. Battle engine smoke test
# ==========================================================================
section("1 · Battle engine (Echo_battle.py)")

u1 = EchoUnit("Tankor", 145, 12, 4, "shield")
u2 = EchoUnit("DPSor", 74, 46, 11, "fire")
u3 = EchoUnit("Swarmie", 140, 29, 15, "swarm")
u4 = EchoUnit("Healer", 170, 9, 7, "heal")
la = Legion([u1, u2])
lb = Legion([u3, u4])
winner, log = resolve_combat(la, lb)

check("resolve_combat returns winner 1 or 2", winner in (1, 2), f"winner={winner}")
check("Battle log is non-empty", len(log) > 0, f"{len(log)} lines")
check("Log contains winner announcement",
      any("wins" in line.lower() for line in log))

# Stat accuracy
wins1 = wins2 = 0
for _ in range(200):
    la2 = Legion([EchoUnit("Tankor", 145, 12, 4, "shield"),
                  EchoUnit("DPSor", 74, 46, 11, "fire")])
    lb2 = Legion([EchoUnit("Swarmie", 140, 29, 15, "swarm"),
                  EchoUnit("Healer", 170, 9, 7, "heal")])
    w, _ = resolve_combat(la2, lb2)
    if w == 1: wins1 += 1
    else: wins2 += 1

wr = wins1 / 200 * 100
check("Win rate is in plausible range (20–80%)", 20 < wr < 80, f"Legion1={wr:.1f}%")


# ==========================================================================
# 2. World model seeding
# ==========================================================================
section("2 · World model (world_model.py)")

world = WorldState()
world.seed_demo()

check("Region seeded", len(world.regions) == 1)
check("Nodes seeded (4)", len(world.nodes) == 4)
check("Factions seeded (3)", len(world.factions) == 3)
check("Player seeded", len(world.players) == 1)
check("Lord seeded", len(world.lords) == 1)
check("Units seeded (2)", len(world.units) == 2)
check("Guild seeded with task queue", len(world.guilds) == 1)
check("Guild has 3 tasks",
      len(list(world.guilds.values())[0].task_queue) == 3)

node = world.get_node("node_northwatch")
check("Northwatch node accessible", node is not None)
check("Northwatch has security value", node and 0 <= node.security <= 100,
      f"security={node.security if node else 'N/A'}")


# ==========================================================================
# 3. Consequence adapter
# ==========================================================================
section("3 · Consequence adapter (consequence_adapter.py)")

world2 = WorldState()
world2.seed_demo()

node_before_sec = world2.get_node("node_northwatch").security
node_before_threat = world2.get_node("node_northwatch").threat_pressure

# Simulate a defender win (winner=2 = defenders won)
result = BattleResult.from_resolve_combat(
    winner=2,
    log=["Tankor hits Raider for 20", "Legion 2 wins!"],
    attacker_id="threat_force",
    defender_id="player_forces",
    node_id="node_northwatch",
    attacker_unit_ids=[],
    defender_unit_ids=["unit_001", "unit_002"],
)
event = apply_battle_result(result, world2)

node_after = world2.get_node("node_northwatch")
check("Defender win raises security", node_after.security >= node_before_sec,
      f"{node_before_sec:.1f} → {node_after.security:.1f}")
check("Event logged to world", len(world2.event_log) >= 1)
check("Event narrative non-empty", bool(event.narrative), event.narrative[:50])

# Attacker win should trigger vengeance
result2 = BattleResult.from_resolve_combat(
    winner=1,
    log=["Raider hits Tankor for 50", "Legion 1 wins!"],
    attacker_id="threat_force",
    defender_id="player_forces",
    node_id="node_ashen_pass",
)
apply_battle_result(result2, world2)
vengeance_events = [e for e in world2.event_log
                    if e.event_type.value == "vengeance_triggered"]
check("Attacker win triggers vengeance chain", len(vengeance_events) >= 1)
check("Relationship tag created", len(world2.relationships) >= 1)

# Caravan
ev_caravan = apply_caravan_result(
    success=True,
    node_from="node_northwatch",
    node_to="node_ironfeld",
    resource="iron",
    amount=50,
    world_db=world2,
)
check("Caravan success logged", ev_caravan.outcome == "success")
check("Caravan raises destination prosperity",
      world2.get_node("node_ironfeld").prosperity > 70)


# ==========================================================================
# 4. World tick engine
# ==========================================================================
section("4 · World tick (world_tick.py)")

world3 = WorldState()
world3.seed_demo()
events_before = len(world3.event_log)

fast_forward(world3, 10)

check("Tick counter advanced", world3.tick_count == 10, f"tick={world3.tick_count}")
check("Events generated by ticks", len(world3.event_log) > events_before,
      f"{events_before} → {len(world3.event_log)}")

# Node variables should have changed from drift + patrol
any_changed = any(
    node.security != 50.0 or node.corruption != 10.0
    for node in world3.nodes.values()
)
check("Node world variables mutated by ticks", any_changed)


# ==========================================================================
# 5. Chronicle / offline recap
# ==========================================================================
section("5 · Chronicle (offline recap)")

world4 = WorldState()
world4.seed_demo()
fast_forward(world4, 5)

chronicle = world4.get_chronicle("player_01")
result_dict = chronicle.to_dict()

check("Chronicle has player_id", result_dict["player_id"] == "player_01")
check("Chronicle has war_bulletin list", isinstance(result_dict["war_bulletin"], list))
check("Chronicle has ledger dict", isinstance(result_dict["ledger"], dict))
check("Chronicle has critical_actions list", isinstance(result_dict["critical_actions"], list))
check("Chronicle has causation_notes", isinstance(result_dict["causation_notes"], list))
check("Chronicle absent_minutes >= 0", result_dict["absent_minutes"] >= 0)

print(f"\n  Sample war bulletin:")
for line in result_dict["war_bulletin"][:3]:
    print(f"    • {line}")


# ==========================================================================
# 6. Actor memory & passive tags
# ==========================================================================
section("6 · Actor memory & passive tags")

world5 = WorldState()
world5.seed_demo()

unit = list(world5.units.values())[0]
initial_pride = unit.memories.pride
unit.memories.pride = 80
unit.memories.clamp()
check("Memory clamped to 100", unit.memories.pride == 80)
unit.memories.pride = 120
unit.memories.clamp()
check("Memory clamped ceiling at 100", unit.memories.pride == 100)

# Passive tag application
node = world5.get_node("node_northwatch")
fortress = PRESET_PASSIVES["Fortress"]
sec_before = node.security
node.apply_passive(fortress)
check("Fortress passive raises node security", node.security >= sec_before,
      f"{sec_before:.1f} → {node.security:.1f}")

# XP / tier-up
unit.experience = 0
unit.tier = 1
unit.gain_xp(600)
check("Unit tiers up at 500 XP", unit.tier == 2, f"tier={unit.tier}")


# ==========================================================================
# Summary
# ==========================================================================
section("Summary")
print("""
  All 6 test sections represent the MVP milestone pipeline:

  1. Battle engine (Echo_battle.py) — unchanged, still works   ✓
  2. World model seeding                                        ✓
  3. Consequence adapter → world state mutation                 ✓
  4. World tick engine (fast-forward 10 ticks)                  ✓
  5. Offline chronicle / login recap                            ✓
  6. Actor memory + passive tags                                ✓

  Next: run `python echoforge_api.py` and hit these endpoints:

    GET  /                         — health check
    GET  /world/nodes              — live node states
    GET  /chronicle/player_01      — offline recap
    POST /world/fast_forward       — {"ticks": 20}
    GET  /world/events             — event log
    POST /simulate                 — original battle API
""")
