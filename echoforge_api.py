"""
EchoForge API — Unified Flask server
Exposes tactical simulation variables alongside global world management profiles.
"""

import os
import sys
import time
from flask import Flask, request, jsonify

# Fix Python path so it can find echo_battle.py if it is in the parent directory
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from echo_battle import EchoUnit, Legion, resolve_combat
from world_model import WorldState, PRESET_PASSIVES
from world_tick import run_world_tick, fast_forward, run_tick_loop

# Initialize Flask application
app = Flask(__name__)

# ---------------------------------------------------------------------------
# Dynamic Mood Server Profiling Layer
# ---------------------------------------------------------------------------
SERVER_PROFILES = {
    "standard": {
        "name": "Standard Sandbox",
        "xp_modifier": 1.0,
        "threat_drift": 0.5,
        "evolution_mutation_rate": 1.0
    },
    "crucible": {
        "name": "The Crucible (Aggressive Progression)",
        "xp_modifier": 3.0,
        "threat_drift": 1.8,
        "evolution_mutation_rate": 2.5
    },
    "cozy": {
        "name": "The Expanse (Cozy Strategy)",
        "xp_modifier": 0.5,
        "threat_drift": 0.1,
        "evolution_mutation_rate": 0.5
    }
}

# Default Active runtime properties configuration
ACTIVE_PROFILE = SERVER_PROFILES["standard"]

# Shared runtime state container initialized and started
world = WorldState()
world.seed_demo()
run_tick_loop(world, tick_seconds=10)


# ---------------------------------------------------------------------------
# Server profile management route
# ---------------------------------------------------------------------------
@app.route("/world/profile", methods=["GET", "POST"])
def manage_server_profile():
    """Allows setting or checking the environment profile rule variance configuration."""
    global ACTIVE_PROFILE
    if request.method == "POST":
        data = request.get_json(force=True)
        profile_key = data.get("profile", "standard")
        if profile_key in SERVER_PROFILES:
            ACTIVE_PROFILE = SERVER_PROFILES[profile_key]
            return jsonify({
                "status": "profile_changed",
                "active_profile": ACTIVE_PROFILE
            })
        return jsonify({"error": f"Invalid profile key. Options: {list(SERVER_PROFILES.keys())}"}), 400
        
    return jsonify({
        "current_active_profile": ACTIVE_PROFILE,
        "available_profiles": SERVER_PROFILES
    })


# ---------------------------------------------------------------------------
# Standalone Core Endpoints
# ---------------------------------------------------------------------------
@app.route("/world/nodes", methods=["GET"])
def world_nodes():
    return jsonify({nid: n.status_summary() for nid, n in world.nodes.items()})


@app.route("/chronicle/<player_id>", methods=["GET"])
def get_chronicle_endpoint(player_id):
    chron = world.get_chronicle(player_id)
    return jsonify(chron.to_dict())


@app.route("/world/fast_forward", methods=["POST"])
def do_fast_forward():
    data = request.get_json(force=True)
    ticks = int(data.get("ticks", 1))
    fast_forward(world, ticks)
    return jsonify({"status": f"fast_forwarded_{ticks}_ticks", "current_tick": world.tick_count})


@app.route("/world/events", methods=["GET"])
def world_events():
    return jsonify({
        "events": [
            {"id": e.id, "type": e.event_type.value, "node": e.node_id, "headline": e.to_headline()}
            for e in world.event_log[-30:]
        ]
    })


@app.route("/sim/combat", methods=["POST"])
def simulate_tactical_combat():
    """
    Accepts raw tactical sim payloads via JSON, maps forces into Legions, 
    executes resolve_combat, and commits the outcome to the strategic chronicle.
    """
    try:
        data = request.get_json(force=True)
        if not data:
            return jsonify({"error": "Missing or malformed payload."}), 400
        
        atk_name = data.get("attacker_legion_name", "Attacking Legion")
        def_name = data.get("defender_legion_name", "Defending Legion")
        raw_attackers = data.get("attackers", [])
        raw_defenders = data.get("defenders", [])
        
        if not raw_attackers or not raw_defenders:
            return jsonify({"error": "Simulations require active forces on both sides."}), 400

        attacker_legion = Legion(name=atk_name)
        for unit in raw_attackers:
            attacker_legion.add_unit(EchoUnit(
                unit_id=unit.get("unit_id"),
                name=unit.get("name", "Unknown Echo"),
                tier=int(unit.get("tier", 1)),
                base_power=float(unit.get("base_power", 50.0))
            ))
            
        defender_legion = Legion(name=def_name)
        for unit in raw_defenders:
            defender_legion.add_unit(EchoUnit(
                unit_id=unit.get("unit_id"),
                name=unit.get("name", "Unknown Guardian"),
                tier=int(unit.get("tier", 1)),
                base_power=float(unit.get("base_power", 50.0))
            ))

        battle_report = resolve_combat(attacker_legion, defender_legion)
        
        # Check if your engine returns a dict or an object with a .to_dict() method
        report_data = battle_report.to_dict() if hasattr(battle_report, "to_dict") else battle_report

        return jsonify({
            "status": "simulation_complete",
            "timestamp_tick": world.tick_count,
            "detailed_combat_recap": report_data
        }), 200

    except Exception as e:
        return jsonify({"error": f"Internal combat loop exception: {str(e)}"}), 500


@app.route("/", methods=["GET"])
def health():
    return jsonify({
        "service": "EchoForge API",
        "status": "running",
        "world_tick": world.tick_count,
        "nodes": len(world.nodes),
        "events_logged": len(world.event_log),
        "active_environment_rules": ACTIVE_PROFILE["name"]
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)