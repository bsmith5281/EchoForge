"""Contract at the boundary of *existing* battle engine and persistent world.

Call record_battle_result after resolving a battle with the upstream engine.
This adapter does not claim to invoke any uninspected upstream battle API.
"""
from dataclasses import dataclass
from src.world.engine import emit, _faction_hostility
from src.world.models import World

@dataclass(frozen=True)
class BattleResult:
    attacker_id: str
    defender_id: str
    winner_id: str
    wounded_ids: tuple[str, ...] = ()
    region_id: str | None = None
    territory_changes: bool = False


def record_battle_result(world: World, result: BattleResult):
    if result.attacker_id == result.defender_id:
        raise ValueError('combatants must differ')
    if result.winner_id not in (result.attacker_id, result.defender_id):
        raise ValueError('winner must be a combatant')
    a, d = world.actors[result.attacker_id], world.actors[result.defender_id]
    region_id = result.region_id or world.nodes[a.node_id].region_id
    if region_id not in world.regions:
        raise ValueError('unknown region')
    wounded = set(result.wounded_ids)
    if not wounded.issubset({a.id, d.id}):
        raise ValueError('wounded IDs must be combatants')
    changes = {}
    for actor_id in sorted(wounded):
        actor = world.actors[actor_id]
        actor.wounds += 1
        changes[f'actor:{actor_id}:wounds'] = 1
    winner = world.actors[result.winner_id]
    loser = d if winner.id == a.id else a
    winner.memory.append(f'won battle against {loser.name} at minute {world.minute}')
    loser.memory.append(f'lost battle to {winner.name} at minute {world.minute}')
    loser.relationships[winner.id] = 'vengeance'
    region = world.regions[region_id]
    region.memory.append(f'battle: {winner.name} defeated {loser.name}')
    if result.territory_changes:
        old = region.controller
        region.controller = winner.faction_id
        changes[f'region:{region_id}:controller'] = winner.faction_id
        if old != winner.faction_id:
            world.factions[winner.faction_id].reputation += 5
            changes[f'faction:{winner.faction_id}:reputation'] = 5
    event = emit(world, 'battle', a.id, region_id,
                 f'{winner.name} defeated {loser.name} in {region.name}',
                 target_id=d.id, changes=changes)
    emit(world, 'aftermath', loser.id, region_id,
         f'{loser.name} remembers defeat by {winner.name}',
         cause_id=event.id, target_id=winner.id,
         changes={f'actor:{loser.id}:relationship:{winner.id}': 'vengeance'})
    _faction_hostility(world, a.id, d.id, event.id, region_id)
    return event
