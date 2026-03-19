import random
import json
from flask import Flask, request, jsonify, send_file
import os

# ============= ECHO FORGE API =============
# Unified battle simulator + web server + API endpoints
# Run: python echoforge_api.py
# Then visit: http://localhost:5000

app = Flask(__name__, static_folder='website', static_url_path='')

# ============= BATTLE ENGINE =============
class EchoUnit:
    def __init__(self, name, hp, atk, spd, special):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.spd = spd
        self.special = special
        self.stunned = False
    
    def is_alive(self):
        return self.hp > 0

class Legion:
    def __init__(self, units):
        self.units = units
        self.alive_units = [u for u in units if u.is_alive()]
    
    def get_alive_units(self):
        self.alive_units = [u for u in self.units if u.is_alive()]
        return self.alive_units

def apply_special(attacker, target, base_damage):
    damage = base_damage
    if attacker.special == "fire" and target.special != "fire":
        damage *= 1.2
    if target.special == "shield":
        damage *= 0.8
    if attacker.special == "stun":
        if random.random() < 0.35:
            target.stunned = True
    return damage

def resolve_combat(legion1, legion2, turns=20):
    log = []
    for turn in range(turns):
        attackers1 = sorted(legion1.get_alive_units(), key=lambda u: u.spd, reverse=True)
        attackers2 = sorted(legion2.get_alive_units(), key=lambda u: u.spd, reverse=True)
        for att in attackers1:
            if not att.is_alive():
                continue
            if att.stunned:
                att.stunned = False
                log.append(f"{att.name} is stunned and skips their turn!")
                continue
            if not legion2.get_alive_units():
                break
            target = random.choice(legion2.get_alive_units())
            base_damage = att.atk * random.uniform(0.8, 1.2)
            damage = apply_special(att, target, base_damage)
            target.hp -= damage
            log.append(f"{att.name} hits {target.name} for {damage:.1f} ({target.hp:.1f} HP left)")
            if att.special == "heal" and att.is_alive():
                heal_amount = att.max_hp * 0.05
                att.hp = min(att.max_hp, att.hp + heal_amount)
                log.append(f"{att.name} heals self for {heal_amount:.1f} ({att.hp:.1f} HP now)")
            if att.special == "swarm" and legion2.get_alive_units():
                if random.random() < 0.4:
                    extra_target = random.choice(legion2.get_alive_units())
                    extra_damage = att.atk * 0.5
                    extra_damage = apply_special(att, extra_target, extra_damage)
                    extra_target.hp -= extra_damage
                    log.append(f"{att.name}'s swarm strikes {extra_target.name} for {extra_damage:.1f}")
        for att in attackers2:
            if not att.is_alive():
                continue
            if att.stunned:
                att.stunned = False
                log.append(f"{att.name} is stunned and skips their turn!")
                continue
            if not legion1.get_alive_units():
                break
            target = random.choice(legion1.get_alive_units())
            base_damage = att.atk * random.uniform(0.8, 1.2)
            damage = apply_special(att, target, base_damage)
            target.hp -= damage
            log.append(f"{att.name} hits {target.name} for {damage:.1f} ({target.hp:.1f} HP left)")
            if att.special == "heal" and att.is_alive():
                heal_amount = att.max_hp * 0.05
                att.hp = min(att.max_hp, att.hp + heal_amount)
                log.append(f"{att.name} heals self for {heal_amount:.1f} ({att.hp:.1f} HP now)")
            if att.special == "swarm" and legion1.get_alive_units():
                if random.random() < 0.6:
                    extra_target = random.choice(legion1.get_alive_units())
                    extra_damage = att.atk * 0.5
                    extra_damage = apply_special(att, extra_target, extra_damage)
                    extra_target.hp -= extra_damage
                    log.append(f"{att.name}'s swarm strikes {extra_target.name} for {extra_damage:.1f}")
        if not legion1.get_alive_units():
            log.append("Legion 2 wins!")
            return 2, log
        if not legion2.get_alive_units():
            log.append("Legion 1 wins!")
            return 1, log
    hp1 = sum(u.hp for u in legion1.get_alive_units())
    hp2 = sum(u.hp for u in legion2.get_alive_units())
    if hp1 > hp2:
        log.append("Legion 1 wins by remaining HP!")
        return 1, log
    else:
        log.append("Legion 2 wins by remaining HP!")
        return 2, log

# ============= HELPER FUNCTIONS =============
def make_legion(units_data):
    units = []
    for u in units_data:
        units.append(EchoUnit(
            name=u.get("name", "Unit"),
            hp=u.get("hp", 100),
            atk=u.get("atk", 10),
            spd=u.get("spd", 10),
            special=u.get("special", None)
        ))
    return Legion(units)

# PRESET LEGIONS
def get_default_legions():
    return {
        "tank_dps": [EchoUnit("Tankor", 155, 13, 4, "shield"), EchoUnit("DPSor", 78, 49, 11, "fire")],
        "swarm_heal": [EchoUnit("Swarmie", 130, 27, 15, "swarm"), EchoUnit("Healer", 160, 8, 7, "heal")],
        "breaker_heavy": [EchoUnit("Breaker", 120, 22, 8, "stun"), EchoUnit("Heavy", 180, 35, 3, "shield")],
        "speed_squish": [EchoUnit("Speedy", 60, 55, 20, "fire"), EchoUnit("Glass", 50, 60, 18, None)]
    }


# ============= API ROUTES =============

# Serve website
@app.route('/')
@app.route('/index.html')
def serve_index():
    return send_file('website/index.html')

@app.route('/styles.css')
def serve_styles():
    return send_file('website/styles.css')

@app.route('/logo.png')
def serve_logo():
    return send_file('assets/logo.png')

# API: Simulate battle between two custom legions
@app.route('/api/simulate', methods=['POST'])
def api_simulate():
    data = request.get_json(force=True)
    legion_a_data = data.get('legion_a', [])
    legion_b_data = data.get('legion_b', [])
    runs = int(data.get('runs', 1))
    wins1 = 0
    wins2 = 0
    sample_log = None
    for i in range(runs):
        legion_a = make_legion(legion_a_data)
        legion_b = make_legion(legion_b_data)
        winner, log = resolve_combat(legion_a, legion_b)
        if i == 0:
            sample_log = log[-20:]
        if winner == 1:
            wins1 += 1
        else:
            wins2 += 1
    return jsonify({'wins1': wins1, 'wins2': wins2, 'runs': runs, 'sample_log': sample_log})

# API: Quick battle with preset legions
@app.route('/api/quick', methods=['GET'])
def api_quick():
    presets = get_default_legions()
    legion_a = Legion(presets['tank_dps'])
    legion_b = Legion(presets['swarm_heal'])
    winner, log = resolve_combat(legion_a, legion_b)
    return jsonify({
        'legion_a': 'Tank+DPS',
        'legion_b': 'Swarm+Heal',
        'winner': winner,
        'log': log[-15:]
    })

# API: Balance test - run many battles between presets
@app.route('/api/balance', methods=['GET'])
def api_balance():
    runs = 100
    presets = get_default_legions()
    wins = {'tank_dps': 0, 'swarm_heal': 0, 'breaker_heavy': 0, 'speed_squish': 0}
    match = list(presets.keys())
    for i in range(runs):
        legion_a = Legion(presets[match[0]])
        legion_b = Legion(presets[match[1]])
        winner, _ = resolve_combat(legion_a, legion_b)
        if winner == 1:
            wins[match[0]] += 1
        else:
            wins[match[1]] += 1
    return jsonify({
        'legion_a': match[0],
        'legion_b': match[1],
        'wins_a': wins[match[0]],
        'wins_b': wins[match[1]],
        'runs': runs,
        'win_rate_a': round(wins[match[0]] / runs * 100, 1),
        'win_rate_b': round(wins[match[1]] / runs * 100, 1)
    })

# API: Get all preset legions
@app.route('/api/presets', methods=['GET'])
def api_presets():
    presets = get_default_legions()
    return jsonify({
        'tank_dps': [{'name': 'Tankor', 'hp': 155, 'atk': 13, 'spd': 4, 'special': 'shield'}, {'name': 'DPSor', 'hp': 78, 'atk': 49, 'spd': 11, 'special': 'fire'}],
        'swarm_heal': [{'name': 'Swarmie', 'hp': 130, 'atk': 27, 'spd': 15, 'special': 'swarm'}, {'name': 'Healer', 'hp': 160, 'atk': 8, 'spd': 7, 'special': 'heal'}],
        'breaker_heavy': [{'name': 'Breaker', 'hp': 120, 'atk': 22, 'spd': 8, 'special': 'stun'}, {'name': 'Heavy', 'hp': 180, 'atk': 35, 'spd': 3, 'special': 'shield'}],
        'speed_squish': [{'name': 'Speedy', 'hp': 60, 'atk': 55, 'spd': 20, 'special': 'fire'}, {'name': 'Glass', 'hp': 50, 'atk': 60, 'spd': 18, 'special': None}]
    })

# API: Health check
@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({'status': 'ok', 'message': 'EchoForge API is running!'})

if __name__ == '__main__':
    print('========================================')
    print('  ECHO FORGE - Legion Battle Simulator')
    print('========================================')
    print('  Open http://localhost:5000 in browser')
    print('========================================')
    app.run(host='0.0.0.0', port=5000, debug=True)
