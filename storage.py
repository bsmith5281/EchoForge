from dataclasses import asdict
from pathlib import Path
from .models import World, Actor, Region, Node, Faction, Event
import json, os, tempfile

def save_world(w: World, filename):
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as stream:
            tmp = stream.name
            json.dump({'version': 2, 'world': asdict(w)}, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)

def load_world(filename):
    with open(filename, encoding='utf-8') as stream:
        data = json.load(stream)
    version = data.get('version')
    if version not in (1, 2):
        raise ValueError('unsupported save version')
    state = data['world']
    return World(seed=state['seed'], minute=state['minute'], next_event=state['next_event'],
                 regions={k: Region(**v) for k, v in state['regions'].items()},
                 nodes={k: Node(**v) for k, v in state['nodes'].items()},
                 factions={k: Faction(**v) for k, v in state['factions'].items()},
                 actors={k: Actor(**v) for k, v in state['actors'].items()},
                 chronicle=[Event(**v) for v in state['chronicle']])
