from dataclasses import dataclass, field

@dataclass
class Region:
    id: str
    name: str
    prosperity: int = 50
    danger: int = 20
    memory: list[str] = field(default_factory=list)
    controller: str | None = None

@dataclass
class Node:
    id: str
    region_id: str
    name: str
    neighbors: list[str] = field(default_factory=list)
    supplies: int = 10

@dataclass
class Faction:
    id: str
    name: str
    reputation: int = 0
    treasury: int = 0
    hostilities: dict[str, int] = field(default_factory=dict)

@dataclass
class Actor:
    id: str
    name: str
    faction_id: str
    node_id: str
    role: str = 'patrol'
    memory: list[str] = field(default_factory=list)
    relationships: dict[str, str] = field(default_factory=dict)
    inventory: int = 0
    wounds: int = 0

@dataclass
class Event:
    id: str
    minute: int
    kind: str
    actor_id: str
    region_id: str
    cause_id: str | None = None
    target_id: str | None = None
    changes: dict[str, int | str] = field(default_factory=dict)
    summary: str = ''

@dataclass
class World:
    seed: int
    minute: int = 0
    regions: dict[str, Region] = field(default_factory=dict)
    nodes: dict[str, Node] = field(default_factory=dict)
    factions: dict[str, Faction] = field(default_factory=dict)
    actors: dict[str, Actor] = field(default_factory=dict)
    chronicle: list[Event] = field(default_factory=list)
    next_event: int = 1
