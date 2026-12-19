import hashlib
import random
from .models import Event, World

def _rng(seed, minute, key):
    digest = hashlib.sha256(f'{seed}:{minute}:{key}'.encode()).digest()
    return random.Random(int.from_bytes(digest[:8], 'big'))

def emit(w: World, kind: str, actor_id: str, region_id: str, summary: str,
         cause_id=None, target_id=None, changes=None) -> Event:
    event = Event(f'e{w.next_event:07d}', w.minute, kind, actor_id, region_id,
                  cause_id, target_id, changes or {}, summary)
    w.next_event += 1
    w.chronicle.append(event)
    return event

def _faction_hostility(w, aggressor_id, victim_id, cause_id, region_id):
    aggressor = w.actors[aggressor_id]
    victim = w.actors[victim_id]
    if aggressor.faction_id == victim.faction_id:
        return
    faction = w.factions[victim.faction_id]
    prior = faction.hostilities.get(aggressor.faction_id, 0)
    faction.hostilities[aggressor.faction_id] = min(100, prior + 10)
    emit(w, 'faction_response', victim_id, region_id,
         f'{faction.name} increased hostility toward {w.factions[aggressor.faction_id].name}',
         cause_id=cause_id, target_id=aggressor_id,
         changes={f'faction:{faction.id}:hostility:{aggressor.faction_id}': 10})

def theft(w: World, thief_id: str, victim_id: str, amount=1):
    if type(amount) is not int or amount <= 0:
        raise ValueError('amount must be positive integer')
    thief, victim = w.actors[thief_id], w.actors[victim_id]
    if thief_id == victim_id or thief.node_id != victim.node_id:
        raise ValueError('must be two co-located actors')
    if victim.inventory < amount:
        raise ValueError('insufficient inventory')
    thief.inventory += amount
    victim.inventory -= amount
    region = w.nodes[thief.node_id].region_id
    e = emit(w, 'theft', thief_id, region,
             f'{thief.name} stole {amount} supplies from {victim.name}',
             target_id=victim_id,
             changes={f'actor:{thief_id}:inventory': amount, f'actor:{victim_id}:inventory': -amount})
    thief.memory.append(f'{e.id}: stole from {victim.name}')
    victim.memory.append(f'{e.id}: robbed by {thief.name}')
    victim.relationships[thief_id] = 'vengeance'
    thief.relationships[victim_id] = 'distrusted'
    w.regions[region].memory.append(f'{e.id}: theft')
    emit(w, 'vengeance', victim_id, region, f'{victim.name} seeks vengeance against {thief.name}',
         cause_id=e.id, target_id=thief_id,
         changes={f'actor:{victim_id}:relationship:{thief_id}': 'vengeance'})
    _faction_hostility(w, thief_id, victim_id, e.id, region)
    return e

def advance_world(w: World, minutes: int):
    if type(minutes) is not int or minutes < 0:
        raise ValueError('minutes must be a nonnegative integer')
    for _ in range(minutes):
        w.minute += 1
        for actor_id in sorted(w.actors):
            actor = w.actors[actor_id]
            node = w.nodes[actor.node_id]
            interval = 10 if actor.role == 'patrol' else 15 if actor.role == 'caravan' else None
            rng = _rng(w.seed, w.minute, actor_id)
            if interval and node.neighbors and rng.randrange(interval) == 0:
                dest_id = rng.choice(sorted(node.neighbors))
                if dest_id not in w.nodes:
                    raise ValueError(f'unknown neighbor {dest_id}')
                dest = w.nodes[dest_id]
                actor.node_id = dest_id
                changes = {f'actor:{actor_id}:node': dest_id}
                if actor.role == 'caravan' and node.supplies:
                    node.supplies -= 1
                    dest.supplies += 1
                    dest_region = w.regions[dest.region_id]
                    increment = min(1, 100 - dest_region.prosperity)
                    dest_region.prosperity += increment
                    changes[f'node:{node.id}:supplies'] = -1
                    changes[f'node:{dest.id}:supplies'] = 1
                    changes[f'region:{dest.region_id}:prosperity'] = increment
                emit(w, actor.role, actor_id, dest.region_id,
                     f'{actor.name} traveled to {dest.name}', changes=changes)
        if w.minute % 10 == 0:
            for region_id in sorted(w.regions):
                region = w.regions[region_id]
                direction = _rng(w.seed, w.minute, region_id).choice((-1, 1))
                next_danger = max(0, min(100, region.danger + direction))
                delta = next_danger - region.danger
                region.danger = next_danger
                emit(w, 'region', 'system', region_id,
                     f'{region.name} danger changed by {delta:+d}', changes={f'region:{region_id}:danger': delta})
    return w
