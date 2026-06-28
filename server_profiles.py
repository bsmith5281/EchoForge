"""
EchoForge Server Profiles — world variance configuration
Each profile is a frozen dataclass that gets injected into world_tick.py
so different server instances run the same engine but feel completely different.

Usage:
    from server_profiles import get_profile, PROFILES
    profile = get_profile("crucible")
    # Pass profile into WorldTickConfig and the tick engine reads it
"""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ServerProfile:
    """
    Immutable configuration that modifies tick-layer math per world instance.
    All multipliers are relative (1.0 = baseline).
    """
    id: str
    display_name: str
    tagline: str

    # ── Tick rate modifiers ─────────────────────────────────────────────────
    combat_tick_hz: float = 4.0          # tactical sim frequency
    world_tick_seconds: int = 60         # real seconds between world ticks
    chronicle_interval_ticks: int = 5    # world ticks between chronicle flush

    # ── XP and evolution ───────────────────────────────────────────────────
    xp_multiplier: float = 1.0           # applied to all unit XP gains
    evolution_threshold_multiplier: float = 1.0  # <1 = faster evolution
    evolution_mutation_rate: float = 0.0  # 0–1 chance of mutating to alt path
    unit_death_permanent: bool = False   # True = permadeath for offline units

    # ── Resource and economy ───────────────────────────────────────────────
    resource_multiplier: float = 1.0     # gold/essence gain rate
    caravan_risk_multiplier: float = 1.0 # scales loss probability on caravans

    # ── Threat and world drift ─────────────────────────────────────────────
    threat_growth_rate: float = 1.0      # how fast threat_pressure rises
    corruption_growth_rate: float = 1.0  # how fast corruption creeps
    security_decay_rate: float = 1.0     # how fast security falls without patrol

    # ── Combat difficulty ──────────────────────────────────────────────────
    enemy_hp_multiplier: float = 1.0     # scales procedural threat units
    enemy_atk_multiplier: float = 1.0

    # ── World feel ─────────────────────────────────────────────────────────
    magic_saturation: float = 0.0        # 0–100; biases magical evolution paths
    offline_safety: float = 0.5          # 0–1; reduces casualty chance when AFK
    event_frequency: float = 1.0         # scales random event roll probability


# ---------------------------------------------------------------------------
# Profiles — add as many as you want; keep baseline as the reference
# ---------------------------------------------------------------------------

PROFILES: dict[str, ServerProfile] = {

    "baseline": ServerProfile(
        id="baseline",
        display_name="Ashenvale Standard",
        tagline="Balanced progression. The default world.",
    ),

    "crucible": ServerProfile(
        id="crucible",
        display_name="The Crucible",
        tagline="Fast evolution, lethal enemies, permanent unit loss.",
        xp_multiplier=3.0,
        evolution_threshold_multiplier=0.5,   # evolve twice as fast
        evolution_mutation_rate=0.4,           # higher chance of alt paths
        unit_death_permanent=True,
        resource_multiplier=2.0,
        threat_growth_rate=2.5,
        corruption_growth_rate=2.0,
        security_decay_rate=2.0,
        enemy_hp_multiplier=1.5,
        enemy_atk_multiplier=1.6,
        caravan_risk_multiplier=1.8,
        offline_safety=0.1,                   # AFK is dangerous
        event_frequency=1.8,
        combat_tick_hz=8.0,                   # faster combat tick
        world_tick_seconds=30,                # world moves faster
    ),

    "expanse": ServerProfile(
        id="expanse",
        display_name="The Expanse",
        tagline="Slow burn. Long journeys. Deep progression milestones.",
        xp_multiplier=0.5,
        evolution_threshold_multiplier=2.0,   # takes longer to evolve
        evolution_mutation_rate=0.1,
        resource_multiplier=0.7,
        threat_growth_rate=0.4,
        corruption_growth_rate=0.3,
        security_decay_rate=0.4,
        caravan_risk_multiplier=0.4,          # safer trade routes
        offline_safety=0.9,                   # AFK is safe
        event_frequency=0.5,
        world_tick_seconds=180,               # time moves slowly
        chronicle_interval_ticks=10,
    ),

    "aether_flux": ServerProfile(
        id="aether_flux",
        display_name="Aether Flux",
        tagline="Magic-saturated. All units evolve toward mystical variants.",
        magic_saturation=80.0,
        evolution_mutation_rate=0.6,
        xp_multiplier=1.2,
        corruption_growth_rate=1.5,           # magic breeds corruption
        event_frequency=1.4,
        resource_multiplier=1.3,
    ),

    "cozy": ServerProfile(
        id="cozy",
        display_name="Cozy Frontier",
        tagline="Low threat. Safe offline farming. Explore at your own pace.",
        xp_multiplier=0.8,
        threat_growth_rate=0.2,
        corruption_growth_rate=0.1,
        security_decay_rate=0.2,
        enemy_hp_multiplier=0.6,
        enemy_atk_multiplier=0.5,
        caravan_risk_multiplier=0.2,
        offline_safety=0.95,
        event_frequency=0.3,
        resource_multiplier=1.1,
    ),
}


def get_profile(profile_id: str) -> ServerProfile:
    """Return a profile by id, falling back to baseline if unknown."""
    return PROFILES.get(profile_id, PROFILES["baseline"])


def list_profiles() -> list[dict]:
    """Return a summary list suitable for an API /world/profiles endpoint."""
    return [
        {
            "id": p.id,
            "display_name": p.display_name,
            "tagline": p.tagline,
            "xp_multiplier": p.xp_multiplier,
            "threat_growth_rate": p.threat_growth_rate,
            "offline_safety": p.offline_safety,
            "unit_death_permanent": p.unit_death_permanent,
        }
        for p in PROFILES.values()
    ]
