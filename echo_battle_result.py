def apply_battle_result(result: BattleResult, node_id: str, world_db: WorldState):
    node = world_db.get_node(node_id)
    node.security += result.defender_margin * 0.1
    node.threat_pressure -= result.attacker_casualties * 0.05
    for actor in result.survivor_actors:
        actor.memory["fear"] = max(0, actor.memory["fear"] - 5)
        actor.memory["pride"] = min(100, actor.memory["pride"] + 10)
    world_db.log_event(WorldEvent(node_id, "combat", result))