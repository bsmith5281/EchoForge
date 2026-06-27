# EchoForge Project Document

## Vision

EchoForge is an open-world MMORTS that blends embodied MMO exploration, guild-led strategic coordination, autochess-style passive synergies, and persistent world simulation. Players roam the world as a Lord or bonded champion, while their holdings, patrols, caravans, and faction commitments continue shaping the map even when they are offline. Persistent worlds are defined by actions that continue altering the world state over time, and asynchronous multiplayer structures work best when player intent can persist beyond a single play session.[cite:137][cite:156]

The core fantasy is: **a player can act as a hero on the ground, a commander at the tactical layer, and a political stakeholder in a larger national war effort at the strategic layer**. Auto-battler systems emphasize pre-battle planning, roster composition, and trait synergy, which makes them a natural fit for a game where doctrine and unit identity matter as much as real-time execution.[cite:146]

## High-Level Pillars

### Living world

The world continues to simulate after logout through patrol resolution, caravan movement, territorial pressure, faction politics, corruption, prosperity, and regional conflict. A persistent world feels alive when player actions leave lasting traces and those traces remain visible to others later.[cite:137][cite:147]

### Embodied strategy

Players do not only manage icons on a map. They can physically explore the world as their Lord or as a bonded recruited unit, allowing the game to preserve the immediacy and identity attachment of an MMO while still supporting strategic command structures.[cite:142]

### Deferred agency

Player power comes primarily from standing orders, doctrine, roster passives, and political commitments rather than high-frequency micro alone. Asynchronous multiplayer design is strongest when players can initiate actions, leave, and still have meaningful consequences unfold after they disconnect.[cite:142][cite:144][cite:156]

### Social command

Guilds, factions, and nations form a multi-layer social hierarchy. This hierarchy gives structure to cooperative decision-making and allows local group management to scale into realm-wide consequences.

## Core Structure

### Player level

Each player has:
- A persistent **Lord** identity.
- A roster of recruited units.
- A subset of **bonded champions** that can be directly embodied.
- A personal doctrine set that influences patrols, logistics, growth, and battlefield behavior.
- Autochess-style passive tags granted by roster composition, Lord traits, equipment, and territory bonuses.

### Guild level

Guilds function as command organizations. The Guild Master deploys guild-level units, assigns strategic tasks, and sets an ordered priority stack for guild operations. This fits the MMORTS concept because it transforms the guild from a chat/social wrapper into a real command node inside the world simulation.

Guild system roles:
- **Guild Master**: sets strategic priorities, approves major deployments, controls guild doctrine packages.
- **Officers**: manage logistics, patrol regions, recruitment targets, or diplomatic relations.
- **Members**: fulfill missions, directly control deployed units, escort caravans, defend holdings, scout, and contribute specialized rosters.

Guild task queue examples:
1. Defend Northwatch.
2. Escort iron caravans.
3. Recruit Marshbinder faction.
4. Clear beast nests near trade roads.
5. Sabotage rival fortification efforts.

Priority order matters because the world simulation should resolve scarce labor, unit availability, and logistics against the guild's declared importance stack.

### Faction level

Factions are recruitable political, cultural, military, mercantile, or mystical blocs. They are not just reputation tracks; they are living sub-powers that can align with larger geopolitical entities. Recruiting factions into a shared cause changes regional capabilities, passive bonuses, available units, and event pools.

Each faction contributes:
- Unique unit lines.
- Passive tags and doctrines.
- Regional modifiers.
- Diplomatic baggage.
- Resource access.
- Event chains.

### Nation level

Nations are supra-faction alignments that unify multiple factions under a shared objective. This absolutely fits the MMORTS theorycraft because it creates a natural bridge between player action, guild coordination, and world-scale territorial evolution.

Nation design goals:
- Aggregate many smaller faction contributions into shared macro growth.
- Make political recruitment strategically meaningful.
- Let national health influence every member region.
- Turn diplomacy and management into visible map change.

A nation grows in unison through combined contributions from its member factions, guilds, and players. Strong recruitment into the national project should increase total economic throughput, military capacity, and regional resilience, while internal mismanagement should create fragmentation, corruption, and secession pressure.

## Why this fits the MMORTS concept

Yes, the guild-faction-nation structure fits very well. MMOs depend on social identity and persistence, while RTS structures depend on delegated control, prioritization, logistics, and scalable command. Combining guild command queues with faction recruitment and nation-level objectives creates a coherent MMORTS stack rather than an unrelated feature pile.[cite:137][cite:156]

It works because each layer answers a different fantasy:
- **Player**: embodiment and progression.
- **Guild**: command and coordination.
- **Faction**: ideological and mechanical specialization.
- **Nation**: macro identity and map-scale consequence.

## Autochess passive integration

Autochess passives should not live only inside combat. Their real value is that they can become world rules that alter logistics, diplomacy, growth, ecology, and regional behavior. Auto-battlers are most strategically distinct when roster composition changes how the broader system behaves, not just damage output.[cite:146][cite:148]

Passive sources:
- Lord bloodline or origin.
- Bonded champion roster mix.
- Guild doctrine package.
- Recruited faction affiliations.
- Nation alignment.
- Controlled biome or territory type.

Examples:
- **Fortress**: stronger siege resistance, slower expansion, higher infrastructure retention.
- **Trade**: more contracts, higher prosperity, increased raider attraction.
- **Spirit**: battlefield echoes reveal intel, but corruption and anomalies rise.
- **Swarm**: rapid replenishment, weaker individual veterans, stronger attritional warfare.
- **Oathbound**: better alliance cohesion and militia morale, harsher penalties for betrayal.

## Command and control model

### Player command

Players can directly:
- Explore the world as Lord or bonded unit.
- Accept or reject missions.
- Recruit units and factions.
- Configure standing orders.
- Join guild operations.
- Temporarily assume direct control over field deployments.

### Guild command

Guild Masters assign operations in a priority queue. Units marked as player-controlled remain controlled by players in live events, but their strategic assignment comes from guild command intent. This creates a hybrid model: **top-down strategic direction with bottom-up execution**.

This is the right fit for a living MMORTS because it allows leadership to matter without reducing members to spectators.

### Nation command

Nation objectives should be broader and slower:
- Secure trade corridor.
- Recruit three frontier factions.
- Stabilize corruption in the eastern marsh.
- Capture and fortify river crossings.
- Maintain food surplus for winter.

Nation objectives should provide bonuses if enough factions and guilds align with them, and penalties if the nation fragments into competing agendas.

## Simulation architecture

### Recommended tick structure

The ideal architecture is layered rather than based on one global tick rate. Tick rate is a trade-off between precision and infrastructure cost, and slower authoritative rates are common when the game prioritizes simulation breadth over shooter-level precision.[cite:160][cite:161]

Recommended clocks:
- **Combat tick**: 250 ms (4 Hz) for formations, attacks, cooldowns, passive aura checks, morale, and capture progress.
- **World tick**: 60 seconds for patrol resolution, caravans, economy, faction drift, corruption, loyalty, and security changes.
- **Chronicle tick**: 5 minutes for event bundling, major-change detection, and offline recap generation.

This layered model preserves readable RTS combat while allowing broad world simulation and meaningful offline progression.

## Standing Orders Matrix

The Standing Orders Matrix is the backbone of deferred agency.

### Border doctrine
- Ignore trespassers.
- Shadow intruders.
- Tax passage.
- Challenge and detain.
- Expel by force.
- Kill on sight.

### Patrol doctrine
- Defend roads.
- Defend settlements.
- Hunt scouts.
- Suppress monsters.
- Intercept raids.
- Push frontier pressure.

### Logistics doctrine
- Safe routes.
- Fast routes.
- Hidden routes.
- Heavy convoys.
- Light skirmish movement.

### Growth doctrine
- Train elites.
- Recruit locals.
- Hire mercenaries.
- Exploit aggressively.
- Preserve ecology.

### Casualty doctrine
- Preserve veterans.
- Preserve bonded units.
- Expend recruits.
- Rescue wounded.
- No retreat.

### Arcane doctrine
- Safe use.
- Opportunistic use.
- Weaponize anomalies.
- Ritualize battlefield remains.
- Forbid experimentation.

These decisions should be sticky and expensive to change, which forces identity, commitment, and downstream consequences.

## World variables

Every region should track the following values:
- Security
- Prosperity
- Loyalty
- Corruption
- Ecological stability
- Supply health
- Threat pressure
- National cohesion
- Faction alignment strength

These variables create the bridge between moment-to-moment decisions and long-term world change. Persistent systems matter when actions remain visible in the environment after the player logs out.[cite:147]

## Offline recap system

A login recap is essential to the concept. It turns absence into narrative evidence that the world kept moving.

The recap should include four layers:

### War bulletin
Three to five major headlines summarizing what happened while the player was gone.

Example headlines:
- Northwatch held against a probing siege.
- Iron caravan lost in Ashen Pass.
- Marshbinder faction joined the national cause.
- Eastern Mire corruption reached unstable.

### Ledger of consequence
Net changes in key resources, units, and territory state.

### Critical actions
Immediate decisions requiring player attention, such as rescue missions, counterattacks, doctrine changes, or faction negotiations.

### Causation notes
A short explanation of how player passives, doctrines, or guild priorities contributed to the outcome. This is the teaching layer that makes the world feel reactive instead of random.

## Guild, faction, and nation interplay

The strongest version of this design makes all three layers interdependent:
- Guilds execute high-priority regional action.
- Factions provide identity, specialized units, and political leverage.
- Nations transform many local wins into shared growth or shared collapse.

Example loop:
1. A guild receives a nation directive to secure a marsh corridor.
2. Officers prioritize scouting, road defense, and faction diplomacy.
3. Members escort caravans and directly control deployments in live encounters.
4. The guild recruits the Marshbinders and the Fen Traders.
5. National cohesion rises and the corridor economy improves.
6. The region gains prosperity, but corruption also rises due to Spirit doctrine overuse.
7. Returning players receive a chronicle summarizing the gains, losses, and emergent threats.

This is the exact sort of chain that makes the MMORTS identity feel coherent.

## MVP scope

A realistic first implementation should be constrained.

### Region
- One open-world region.
- Six to ten strategic nodes.
- Three recruitable factions.
- One nation conflict.

### Social structure
- Guilds with Guild Master and officer roles.
- One guild task priority system.
- Nation objective board.

### Core systems
- Lord plus one bonded champion embodiment.
- Six passive tags.
- Standing Orders Matrix with six categories.
- Four recap modules.
- World variables for security, prosperity, loyalty, corruption, and cohesion.

### Event types
- Patrol encounter.
- Caravan escort or loss.
- Node attack or defense.
- Faction recruitment event.
- Corruption spike.
- Rival incursion.

## Data model sketch

### Entities
- Player
- Lord
- Unit
- BondedChampion
- Guild
- GuildRole
- GuildTask
- Faction
- Nation
- Region
- Node
- StandingOrderSet
- PassiveTag
- WorldEvent
- OfflineChronicle

### Key relationships
- Player owns Lord and Units.
- Player belongs to Guild.
- Guild issues GuildTasks.
- GuildTasks target Nodes, Regions, or Factions.
- Factions can align with Nations.
- Nations influence Regions.
- PassiveTags modify Units, GuildTasks, Regions, and WorldEvents.
- OfflineChronicle aggregates WorldEvents over absence windows.

## Repo recommendation

Suggested repository structure:

```text
/Docs
  /Design
    EchoForge_Project_Document.md
    Core_Loop.md
    Systems_Standing_Orders.md
    Systems_Guilds_Factions_Nations.md
    Systems_Offline_Chronicle.md
    Systems_Passives.md
    Simulation_Tick_Model.md
  /Content
    Factions.md
    Nations.md
    Regions.md
/src
  /simulation
  /world
  /guilds
  /factions
  /nations
  /chronicle
  /combat
  /ui
```

## Implementation priorities

1. Build the world-state model and node graph.
2. Implement the layered tick architecture.
3. Implement Standing Orders Matrix evaluation.
4. Implement guild task priority resolution.
5. Implement faction recruitment and nation cohesion logic.
6. Implement passive tag hooks into combat and world simulation.
7. Implement offline chronicle generation and login recap UI.
8. Add embodied Lord and bonded champion traversal.

## Creative north star

The clean pitch for the repo is:

**EchoForge is a living open-world MMORTS where players adventure as Lords or bonded champions, guilds direct prioritized operations, factions rally into nations, and autochess-style passives reshape the world even while players are offline.**

That framing is coherent, mechanically defensible, and strong enough to guide future system decisions.
