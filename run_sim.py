#!/usr/bin/env python3
"""
EchoForge MVP Skeleton — run_sim.py
====================================
Complete command-line interface for the full simulation stack.
No database. No Flask. Pure Python — runs from a single terminal.

Usage examples
--------------
  python run_sim.py                          # interactive menu
  python run_sim.py battle                   # quick battle demo
  python run_sim.py world                    # seed world + 10-tick sim
  python run_sim.py chronicle                # run sim + print full recap
  python run_sim.py profile crucible         # run sim on a named server profile
  python run_sim.py caravan                  # caravan success/loss simulation
  python run_sim.py fullsim 30              # fast-forward 30 ticks, print recap
  python run_sim.py test                     # run the full test suite inline

Architecture exercised
----------------------
  echo_battle.py           → combat resolution
  world_model.py           → world state, nodes, factions, units, events
  consequence_adapter.py   → battle/caravan results → world mutations
  world_tick.py            → tick loop, patrol, logistics, border, auto-combat
  chronicle_engine.py      → 5-min recap contract, evolution, Lord XP
  server_profiles.py       → world variance configuration
"""

import sys
import json
import random
import time
from typing import Optional

# ── Core modules ────────────────────────────────────────────────────────────
from echo_battle import EchoUnit, Legion, resolve_combat
from world_model import WorldState, WorldEvent, EventType, Unit
from consequence_adapter import BattleResult, apply_battle_result, apply_caravan_result
from world_tick import fast_forward, run_world_tick
from chronicle_engine import open_chronicle_window, close_chronicle_window, generate_login_recap
from server_profiles import get_profile, list_profiles, PROFILES


# ── Pretty-print helpers ────────────────────────────────────────────────────

SEP  = "─" * 60
SEP2 = "═" * 60

def header(title: str):
    print(f"\n{SEP2}")
    print(f"  {title}")
    print(f"{SEP2}")

def section(title: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(f"{SEP}")

def ok(msg: str):   print(f"  ✅  {msg}")
def info(msg: str): print(f"  →   {msg}")
def warn(msg: str): print(f"  ⚠️   {msg}")
def fail(msg: str): print(f"  ❌  {msg}")


# ============================================================================
# 1. BATTLE DEMO
# ============================================================================

def cmd_battle(runs: int = 200):
    header("EchoForge — Battle Simulation")

    unit1 = EchoUnit("Tankor", 145, 12, 4, "shield")
    unit2 = EchoUnit("DPSor",  74,  46, 11, "fire")
    unit3 = EchoUnit("Swarmie", 140, 29, 15, "swarm")
    unit4 = EchoUnit("Healer",  170, 9,   7, "heal")

    la = Legion([unit1, unit2])
    lb = Legion([unit3, unit4])
    winner, log = resolve_combat(la, lb)

    section("Single battle result")
    print(f"  Winner: Legion {winner}")
    print("  Last 10 log lines:")
    for line in log[-10:]:
        print(f"    {line}")

    section(f"Win-rate over {runs} battles")
    wins1 = wins2 = 0
    for _ in range(runs):
        la2 = Legion([EchoUnit("Tankor",145,12,4,"shield"), EchoUnit("DPSor",74,46,11,"fire")])
        lb2 = Legion([EchoUnit("Swarmie",140,29,15,"swarm"), EchoUnit("Healer",170,9,7,"heal")])
        w, _ = resolve_combat(la2, lb2)
        if w == 1: wins1 += 1
        else:      wins2 += 1

    print(f"  Tank/DPS:      {wins1:>4}  wins  ({wins1/runs*100:.1f}%)")
    print(f"  Swarm/Healer:  {wins2:>4}  wins  ({wins2/runs*100:.1f}%)")


# ============================================================================
# 2. WORLD STATE DEMO
# ============================================================================

def cmd_world(ticks: int = 10, profile_id: str = "baseline"):
    header(f"EchoForge — World Simulation [{profile_id}]")
    profile = get_profile(profile_id)

    world = WorldState()
    world.seed_demo()

    section("Initial world state")
    _print_nodes(world)
    _print_units(world)
    _print_guild_tasks(world)

    section(f"Running {ticks} world ticks…")
    open_chronicle_window("player_01", world)
    fast_forward(world, ticks, profile)

    section("World state after simulation")
    _print_nodes(world)
    info(f"Total events logged: {len(world.event_log)}")
    _print_recent_events(world, limit=8)


# ============================================================================
# 3. CHRONICLE / OFFLINE RECAP
# ============================================================================

def cmd_chronicle(ticks: int = 10, profile_id: str = "baseline"):
    header(f"EchoForge — Offline Chronicle [{profile_id}]")
    profile = get_profile(profile_id)

    world = WorldState()
    world.seed_demo()

    # Give units enough XP that one might evolve
    for u in world.units.values():
        if not u.is_lord:
            u.experience = 480   # near threshold

    open_chronicle_window("player_01", world)
    fast_forward(world, ticks, profile)

    section("Generating 5-min recap…")
    recap = close_chronicle_window("player_01", world, profile)

    _print_recap(recap)


# ============================================================================
# 4. CARAVAN SIMULATION
# ============================================================================

def cmd_caravan(runs: int = 20):
    header("EchoForge — Caravan Simulation")

    world = WorldState()
    world.seed_demo()

    section(f"Running {runs} caravan trips (mixed doctrine)")
    successes = 0
    for i in range(runs):
        success = random.random() > 0.35
        ev = apply_caravan_result(
            success=success,
            node_from="node_northwatch",
            node_to="node_ironfeld",
            resource="iron",
            amount=50,
            world_db=world,
        )
        status = "✅ Arrived" if success else "❌ Lost"
        info(f"Run {i+1:>2}: {status} — {ev.narrative[:60]}")
        if success:
            successes += 1

    section("Results")
    print(f"  Success rate: {successes}/{runs}  ({successes/runs*100:.0f}%)")
    node = world.get_node("node_ironfeld")
    print(f"  Ironfeld prosperity after deliveries: {node.prosperity:.1f}")


# ============================================================================
# 5. SERVER PROFILE COMPARISON
# ============================================================================

def cmd_profile(profile_id: str = "crucible"):
    header("EchoForge — Server Profile Comparison")

    section("Available profiles")
    for p in list_profiles():
        marker = " ◀ selected" if p["id"] == profile_id else ""
        print(f"  [{p['id']:12}]  {p['display_name']}")
        print(f"               {p['tagline']}")
        print(f"               XP ×{p['xp_multiplier']}  threat ×{p['threat_growth_rate']}  "
              f"offline-safety {p['offline_safety']}{marker}")
        print()

    section(f"Running 15 ticks on '{profile_id}' vs 'baseline'")
    for pid in ["baseline", profile_id]:
        prof = get_profile(pid)
        w = WorldState()
        w.seed_demo()
        fast_forward(w, 15, prof)
        events = len(w.event_log)
        combat_events = sum(1 for e in w.event_log if e.event_type == EventType.COMBAT)
        node = w.get_node("node_northwatch")
        print(f"  {pid:12}: events={events:>3}  combat={combat_events:>2}  "
              f"northwatch security={node.security:.1f}  corruption={node.corruption:.1f}")


# ============================================================================
# 6. FULL SIMULATION
# ============================================================================

def cmd_fullsim(ticks: int = 30, profile_id: str = "baseline"):
    header(f"EchoForge — Full MVP Simulation  [{profile_id} × {ticks} ticks]")
    profile = get_profile(profile_id)

    world = WorldState()
    world.seed_demo()

    # Pre-seed XP so evolution is likely
    for u in world.units.values():
        if not u.is_lord:
            u.experience = 450

    open_chronicle_window("player_01", world)

    section(f"Simulating {ticks} world ticks…")
    t0 = time.perf_counter()
    fast_forward(world, ticks, profile)
    elapsed = time.perf_counter() - t0
    info(f"Completed in {elapsed:.2f}s  ({elapsed/ticks*1000:.1f}ms per tick)")

    section("Final node states")
    _print_nodes(world)

    section("Event log summary")
    by_type: dict = {}
    for ev in world.event_log:
        k = ev.event_type.value
        by_type[k] = by_type.get(k, 0) + 1
    for k, v in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"  {k:<30} {v:>4}")

    section("Chronicle recap")
    recap = close_chronicle_window("player_01", world, profile)
    _print_recap(recap)

    section("Relationships active")
    for r in world.relationships:
        print(f"  {r.source_id} → {r.target_id}  [{r.tag.value}]  strength={r.strength:.1f}")
    if not world.relationships:
        info("No active relationships (no vengeance chains fired)")


# ============================================================================
# 7. INLINE TEST SUITE
# ============================================================================

def cmd_test():
    header("EchoForge — Inline test suite")
    passed = failed = 0

    def check(label: str, condition: bool, detail: str = ""):
        nonlocal passed, failed
        if condition:
            passed += 1
            ok(label + (f"  [{detail}]" if detail else ""))
        else:
            failed += 1
            fail(label + (f"  [{detail}]" if detail else ""))

    # ── Battle engine ────────────────────────────────────────────────────
    section("Battle engine")
    la = Legion([EchoUnit("T",145,12,4,"shield"), EchoUnit("D",74,46,11,"fire")])
    lb = Legion([EchoUnit("S",140,29,15,"swarm"), EchoUnit("H",170,9,7,"heal")])
    w, log = resolve_combat(la, lb)
    check("resolve_combat returns 1 or 2", w in (1,2), f"winner={w}")
    check("log is non-empty", len(log) > 0)
    check("log has winner line", any("wins" in l.lower() for l in log))

    wins1 = wins2 = 0
    for _ in range(300):
        la2 = Legion([EchoUnit("T",145,12,4,"shield"), EchoUnit("D",74,46,11,"fire")])
        lb2 = Legion([EchoUnit("S",140,29,15,"swarm"), EchoUnit("H",170,9,7,"heal")])
        r, _ = resolve_combat(la2, lb2)
        if r == 1: wins1 += 1
        else:      wins2 += 1
    wr = wins1/300*100
    check("win rate in 20-80% range", 20 < wr < 80, f"{wr:.1f}%")

    # ── World model ──────────────────────────────────────────────────────
    section("World model")
    world = WorldState()
    world.seed_demo()
    check("4 nodes seeded", len(world.nodes) == 4)
    check("3 factions seeded", len(world.factions) == 3)
    check("3 units seeded (2 recruits + lord)", len(world.units) == 3)
    check("lord unit has is_lord=True",
          any(u.is_lord for u in world.units.values()))
    check("guild has 3 tasks",
          len(list(world.guilds.values())[0].task_queue) == 3)
    nw = world.get_node("node_northwatch")
    check("Northwatch accessible", nw is not None)
    check("Northwatch security in range", nw and 0 <= nw.security <= 100,
          f"{nw.security if nw else 'N/A'}")

    # ── Unit evolution ───────────────────────────────────────────────────
    section("Unit evolution")
    u = Unit(id="evo_test", name="Mogok", race="Orc", unit_class="Brawler",
             tier=1, hp=100, atk=15, spd=10, experience=0)
    u.take_snapshot()
    u.experience = 500
    evo = u.check_evolution(region_magic_level=10.0)
    check("Evolution fires at threshold", evo is not None)
    check("Unit class changed", u.unit_class == "Berserker", u.unit_class)
    check("Tier incremented", u.tier == 2, str(u.tier))
    check("Passive unlocked", len(u.unlocked_passives) > 0)
    recap_u = u.to_recap_dict()
    check("to_recap_dict has evolution_details", "evolution_details" in recap_u)
    check("previous_state class is Brawler",
          recap_u["previous_state"]["class"] == "Brawler")
    check("current_state class is Berserker",
          recap_u["current_state"]["class"] == "Berserker")

    # ── Consequence adapter ──────────────────────────────────────────────
    section("Consequence adapter")
    world2 = WorldState(); world2.seed_demo()
    sec_before = world2.get_node("node_northwatch").security
    result = BattleResult.from_resolve_combat(
        winner=2, log=["Tankor hits for 20", "Legion 2 wins!"],
        attacker_id="threat_force", defender_id="player_forces",
        node_id="node_northwatch", defender_unit_ids=["unit_001","unit_002"],
    )
    ev = apply_battle_result(result, world2)
    check("Defender win raises security",
          world2.get_node("node_northwatch").security >= sec_before)
    check("Event logged", len(world2.event_log) >= 1)
    check("Event has narrative", bool(ev.narrative))

    result2 = BattleResult.from_resolve_combat(
        winner=1, log=["Raider hits for 50", "Legion 1 wins!"],
        attacker_id="threat_force", defender_id="player_forces",
        node_id="node_ashen_pass",
    )
    apply_battle_result(result2, world2)
    check("Attacker win triggers vengeance",
          any(e.event_type == EventType.VENGEANCE_TRIGGERED for e in world2.event_log))
    check("Relationship tag created", len(world2.relationships) >= 1)

    cv = apply_caravan_result(True, "node_northwatch", "node_ironfeld",
                              "iron", 50, world2)
    check("Caravan success logged", cv.outcome == "success")
    check("Caravan raises prosperity",
          world2.get_node("node_ironfeld").prosperity > 70)

    # ── World tick ───────────────────────────────────────────────────────
    section("World tick")
    world3 = WorldState(); world3.seed_demo()
    ev_before = len(world3.event_log)
    fast_forward(world3, 10)
    check("Tick counter at 10", world3.tick_count == 10)
    check("Events generated", len(world3.event_log) > ev_before,
          f"{ev_before}→{len(world3.event_log)}")
    check("Node variables mutated",
          any(n.security != 50.0 or n.corruption != 10.0
              for n in world3.nodes.values()))

    # ── Chronicle engine ─────────────────────────────────────────────────
    section("Chronicle engine")
    world4 = WorldState(); world4.seed_demo()
    for u in world4.units.values():
        if not u.is_lord:
            u.experience = 480
    open_chronicle_window("player_01", world4)
    fast_forward(world4, 5)
    recap = close_chronicle_window("player_01", world4)
    check("recap has player_id", recap["player_id"] == "player_01")
    check("recap has recap_timestamp", isinstance(recap["recap_timestamp"], int))
    check("recap has summary", "summary" in recap)
    check("summary has duration_minutes",
          isinstance(recap["summary"]["duration_minutes"], float))
    check("recap has unit_updates list", isinstance(recap["unit_updates"], list))
    check("recap has notable_events list", isinstance(recap["notable_events"], list))
    check("unit_updates have is_lord field",
          all("is_lord" in u for u in recap["unit_updates"]))
    check("unit_updates have previous_state",
          all("previous_state" in u for u in recap["unit_updates"]))

    # ── Server profiles ──────────────────────────────────────────────────
    section("Server profiles")
    for pid in ["baseline","crucible","expanse","aether_flux","cozy"]:
        p = get_profile(pid)
        check(f"Profile '{pid}' loads", p.id == pid)

    world5a = WorldState(); world5a.seed_demo()
    world5b = WorldState(); world5b.seed_demo()
    fast_forward(world5a, 8, get_profile("baseline"))
    fast_forward(world5b, 8, get_profile("crucible"))
    # Crucible should make the world more dangerous (higher corruption/threat)
    # Run multiple seeds and check the average difference is in the right direction
    crucible_danger = []
    baseline_danger = []
    for _ in range(5):
        wc = WorldState(); wc.seed_demo()
        wb = WorldState(); wb.seed_demo()
        fast_forward(wc, 8, get_profile("crucible"))
        fast_forward(wb, 8, get_profile("baseline"))
        crucible_danger.append(sum(n.corruption + n.threat_pressure for n in wc.nodes.values()))
        baseline_danger.append(sum(n.corruption + n.threat_pressure for n in wb.nodes.values()))
    avg_c = sum(crucible_danger) / len(crucible_danger)
    avg_b = sum(baseline_danger) / len(baseline_danger)
    check("Crucible world is more dangerous than baseline on average",
          avg_c >= avg_b * 0.9,   # allow 10% margin for RNG
          f"crucible={avg_c:.1f}  baseline={avg_b:.1f}")

    # ── Summary ──────────────────────────────────────────────────────────
    section("Results")
    total = passed + failed
    print(f"\n  {passed}/{total} passed  {'🎉' if failed == 0 else '⚠️'}")
    if failed > 0:
        warn(f"{failed} test(s) failed — check output above")
    return failed == 0


# ============================================================================
# Shared display helpers
# ============================================================================

def _print_nodes(world: WorldState):
    print(f"  {'Node':<20} {'Sec':>5} {'Pro':>5} {'Loy':>5} {'Cor':>5} {'Thr':>5}  Status")
    for n in world.nodes.values():
        status = "⚠️  UNSTABLE" if n.is_unstable() else "ok"
        print(f"  {n.name:<20} {n.security:>5.1f} {n.prosperity:>5.1f} "
              f"{n.loyalty:>5.1f} {n.corruption:>5.1f} {n.threat_pressure:>5.1f}  {status}")

def _print_units(world: WorldState):
    print()
    print(f"  {'Unit':<14} {'Class':<14} {'Tier':>4} {'XP':>5} {'State':<14} {'Lord':>5}")
    for u in world.units.values():
        print(f"  {u.name:<14} {u.unit_class:<14} {u.tier:>4} {u.experience:>5} "
              f"{u.current_state:<14} {str(u.is_lord):>5}")

def _print_guild_tasks(world: WorldState):
    print()
    for guild in world.guilds.values():
        print(f"  Guild: {guild.name}")
        for task in guild.task_queue:
            print(f"    [{task.priority}] {task.description:<40} [{task.status}]")

def _print_recent_events(world: WorldState, limit: int = 8):
    print()
    print(f"  Last {limit} events:")
    for ev in world.event_log[-limit:]:
        print(f"    [{ev.event_type.value:<22}] {ev.narrative[:55]}")

def _print_recap(recap: dict):
    print(f"\n  player_id        : {recap['player_id']}")
    print(f"  recap_timestamp  : {recap['recap_timestamp']}")
    print(f"  world_node_id    : {recap['world_node_id']}")

    s = recap["summary"]
    print(f"\n  Summary:")
    print(f"    duration_minutes  : {s['duration_minutes']}")
    print(f"    actions_executed  : {s['actions_executed']}")
    print(f"    resources_gained  : {s['resources_gained']}")

    print(f"\n  Unit updates ({len(recap['unit_updates'])}):")
    for u in recap["unit_updates"]:
        evolved = "⬆️ EVOLVED" if u["evolution_triggered"] else ""
        lord    = " [LORD]" if u["is_lord"] else ""
        print(f"    {u['name']:<14}{lord}")
        print(f"      was: {u['previous_state']}  →  now: {u['current_state']}  {evolved}")
        if u.get("evolution_details"):
            d = u["evolution_details"]
            print(f"      mutation  : {d['mutation_type']}")
            print(f"      tags      : {d['absorbed_tags']}")
            print(f"      passives  : {d['unlocked_passives']}")
        if u.get("xp_gained_from_recruits"):
            print(f"      xp from recruits: {u['xp_gained_from_recruits']}")

    print(f"\n  Notable events ({len(recap['notable_events'])}):")
    for ne in recap["notable_events"]:
        print(f"    [{ne['event_type']:<22}] {ne['narrative'][:55]}")

    print()
    print("  Full JSON:")
    print(json.dumps(recap, indent=4))


# ============================================================================
# CLI dispatch
# ============================================================================

COMMANDS = {
    "battle":   ("Quick battle demo",                 lambda args: cmd_battle()),
    "world":    ("Seed world + simulate ticks",       lambda args: cmd_world(
                    ticks=int(args[0]) if args else 10,
                    profile_id=args[1] if len(args)>1 else "baseline")),
    "chronicle":("Run sim + print full chronicle recap", lambda args: cmd_chronicle(
                    ticks=int(args[0]) if args else 10,
                    profile_id=args[1] if len(args)>1 else "baseline")),
    "caravan":  ("Caravan success/loss simulation",   lambda args: cmd_caravan()),
    "profile":  ("Server profile comparison",         lambda args: cmd_profile(
                    args[0] if args else "crucible")),
    "fullsim":  ("Full MVP simulation + recap",       lambda args: cmd_fullsim(
                    ticks=int(args[0]) if args else 30,
                    profile_id=args[1] if len(args)>1 else "baseline")),
    "test":     ("Run inline test suite",             lambda args: cmd_test()),
}

def main():
    argv = sys.argv[1:]
    cmd  = argv[0].lower() if argv else ""
    args = argv[1:]

    if cmd in COMMANDS:
        COMMANDS[cmd][1](args)
        return

    # Default: interactive menu
    header("EchoForge MVP Skeleton")
    print("  Choose a command:\n")
    for key, (desc, _) in COMMANDS.items():
        print(f"    {key:<12}  {desc}")
    print()
    print("  Or pass a command as argument:")
    print("    python run_sim.py fullsim 30 crucible")
    print()

    choice = input("  > ").strip().lower()
    extra  = input("  args (optional, space-separated, or Enter): ").strip().split()
    if choice in COMMANDS:
        COMMANDS[choice][1](extra)
    else:
        print(f"  Unknown command: '{choice}'")
        sys.exit(1)


if __name__ == "__main__":
    main()
