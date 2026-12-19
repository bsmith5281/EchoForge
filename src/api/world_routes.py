from dataclasses import asdict
from flask import Blueprint, jsonify, request
from src.world.engine import advance_world, theft
from src.world.recap import recap
from src.world.storage import save_world
from src.battle.bridge import BattleResult, record_battle_result

def world_blueprint(world, save_path=None):
    bp = Blueprint('world', __name__)
    def persist():
        if save_path is not None:
            save_world(world, save_path)
    @bp.get('/api/world')
    def state():
        return jsonify(asdict(world))
    @bp.get('/api/recap')
    def recaps():
        try:
            return jsonify(recap(world, int(request.args.get('since', '0'))))
        except ValueError as err:
            return jsonify(error=str(err)), 400
    @bp.post('/api/world/advance')
    def advance():
        try:
            minutes = (request.get_json(silent=True) or {}).get('minutes', 0)
            advance_world(world, minutes)
            persist()
            return jsonify(minute=world.minute, events=len(world.chronicle))
        except ValueError as err:
            return jsonify(error=str(err)), 400
    @bp.post('/api/world/theft')
    def steal():
        try:
            data = request.get_json(silent=True) or {}
            evt = theft(world, data['thief_id'], data['victim_id'], data.get('amount', 1))
            persist()
            return jsonify(event_id=evt.id), 201
        except (ValueError, KeyError, TypeError) as err:
            return jsonify(error=str(err)), 400
    @bp.post('/api/world/battle-result')
    def battle():
        # Demo adapter. In production ONLY a server-side battle resolver may call this.
        try:
            data = request.get_json(silent=True) or {}
            evt = record_battle_result(world, BattleResult(**data))
            persist()
            return jsonify(event_id=evt.id), 201
        except (ValueError, KeyError, TypeError) as err:
            return jsonify(error=str(err)), 400
    return bp
