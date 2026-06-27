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

## Persistent Consequence System

Persistent consequence is the primary systemic law of EchoForge. Every meaningful interaction should write forward into future simulation by changing actor state, relationship state, location state, institutional state, or server climate. Persistent worlds gain their identity from actions that continue altering state over time, and designers must explicitly define what persists and how those lasting effects shape later play.[cite:147][cite:137][cite:212]

### Actor memory variables

Every player, NPC, caravan captain, commander, settlement leader, and important creature group should carry a memory profile. These variables influence AI behavior, available interactions, combat modifiers, social responses, and event generation.

Recommended actor memory variables:
- **Fear**: raises retreat chance, lowers risk tolerance, increases security requests.
- **Vengeance**: increases pursuit, tracking, retaliation motivation, and reclaim-event generation.
- **Trust**: increases cooperation, discounts, intel sharing, and escort access.
- **Distrust**: raises prices, closes dialogue branches, increases betrayal checks.
- **Loyalty**: increases willingness to defend, contribute, and remain aligned under pressure.
- **Ambition**: increases challenge behavior, opportunism, and rivalry generation.
- **Trauma**: lowers morale recovery, changes dialogue tone, may create region-specific caution behavior.
- **Pride**: improves morale while winning, increases overextension risk.
- **Greed**: raises theft temptation, contract bias, black-market use.
- **Debt**: creates future obligations, favors, and compelled mission hooks.
- **Honor**: reduces certain exploitative choices, strengthens oath responses and treaty weight.
- **Notoriety**: changes how strangers react, unlocks bounty systems, increases surveillance.

Implementation rule: actor memory variables should be bounded, usually on a normalized scale such as -100 to 100 or 0 to 1, and only a subset should be visible to players. The visible layer should be expressed through tags, dialogue shifts, and recap messaging rather than raw numbers.

### Relationship tags

Relationships should be first-class systems, not inferred loosely each time. A relationship exists between players, NPCs, guilds, factions, and nations and should be read by combat, diplomacy, trade, and event systems.

Recommended relationship tags:
- **Trusted**
- **Protected**
- **Indebted**
- **Rival**
- **Blood Feud**
- **Hunted**
- **Blacklisted**
- **Oathbound**
- **Former Ally**
- **Mercantile Partner**
- **Occupier**
- **Liberator**
- **Extortionist**
- **Traitor**
- **Witnessed Atrocity**

Relationship tags should contain:
- Source entity.
- Target entity.
- Tag type.
- Strength.
- Cause event ID.
- Region scope, if local.
- Start time.
- Expiration or decay profile.
- Escalation threshold.

This allows a feud to be local to a valley, a guild reputation to spread across a province, or a national alliance to endure across a season.

### Regional memory

Regions must remember what happened to them. This is the main driver of server divergence and of the promise that each server will look historically different over time.

Each region should store:
- Major conflict log.
- Trade reliability score.
- Predominant threat type.
- Dominant factions and recent rulers.
- Civilian fear and civic confidence.
- Recovery level from war or disaster.
- Resource depletion or abundance traces.
- Environmental scars, such as blight, fire damage, flooding, or necrotic residue.
- Protector guild reputation.
- Raider or occupier reputation.
- Ritual or anomaly saturation.

Regional memory should affect:
- Spawn tables.
- Public event types.
- NPC dialogue.
- Building visuals.
- Available contracts.
- Recruitment costs.
- Tax efficiency.
- Ambush risk.
- Climate drift toward PVE, PVP, or PVPVE tendencies.

### Vengeance and retribution logic

Vengeance should be a structured gameplay loop, not a generic damage buff. It should emerge when a direct harmful action occurs and then propagate through actor, relationship, and region systems.

Core trigger examples:
- Resource theft.
- Caravan ambush.
- Betrayal during alliance play.
- Settlement burning.
- Killing a bonded champion.
- Desecrating dead or stealing relics.
- Repeated border aggression.

Example vengeance chain:
1. Attacker steals iron shipment from defender.
2. Defender gains **Vengeance: Iron Claim** against attacker.
3. Attacker gains **Marked Raider** in the affected region.
4. Local merchants increase prices for attacker-aligned actors.
5. Victim faction posts reclaim contracts.
6. If retaliation succeeds, victim gains restitution and vengeance begins decaying.
7. If retaliation fails repeatedly, blood-feud escalation may occur.

Recommended vengeance outputs:
- Tracking bonuses against the offender.
- Priority access to reclaim missions.
- Temporary morale boost in direct revenge contexts.
- Local militia assistance if the victim is regionally trusted.
- Dialogue and diplomacy changes.
- Bounty creation.
- Escalation into feud, sanction, or national incident if not resolved.

Retribution should have multiple resolution paths:
- Direct revenge in combat.
- Financial restitution.
- Diplomatic apology or tribunal.
- Guild-forced settlement.
- Nation-sanctioned reprisal.

This preserves both roleplay and strategy depth.

### Persistent consequence decay rules

Persistence does not mean permanence in every case. Effects need decay rules so the world remains legible and does not drown in unbounded historical clutter. Designers of persistent systems must carefully calculate how long effects last and what conditions preserve or clear them.[cite:212]

Recommended decay model:
- **Minor event tags**: decay over hours to a few days.
- **Moderate relationship changes**: decay over days to weeks unless reinforced.
- **Regional scars**: decay over weeks through recovery systems or active repair.
- **Institutional reputation**: decays slowly across weeks or seasons.
- **Epoch-defining events**: may persist for a full season or become permanent lore markers.

Decay modifiers:
- Repetition slows decay.
- Public remembrance systems slow decay.
- Repair, reparations, or rituals accelerate decay.
- Betrayal or renewed violence refreshes and strengthens a tag.
- Protected archives, monuments, and chronicle systems can convert temporary consequence into lasting history.

The design goal is to maintain memory without freezing the world. The world should remember enough to develop identity, but forget enough to remain playable.

### Design rules

Use these rules when implementing persistence:
- Every major event writes to at least one actor, one relationship, and one location.
- Every persistent effect must have a readable cause.
- Every readable cause should surface in recap, UI tags, or dialogue.
- Every consequence must define scope: personal, local, regional, national, or server-wide.
- Every consequence must define duration and decay behavior.
- Repetition should matter more than isolated incidents.

## MVP Development Plan

The first MVP should prove four things:
1. The world advances while the player is offline.
2. Guild or faction priorities change simulation outcomes.
3. Autochess-style passives influence both combat and world state.
4. The player receives a readable recap showing why the world changed.

### MVP slice

Build a single-region vertical slice with:
- One world map with 6 to 8 nodes.
- One player Lord.
- One bonded champion.
- Two recruitable factions.
- One guild task priority queue.
- Three passive tags.
- Standing orders for patrol, logistics, and border behavior.
- World variables for security, prosperity, loyalty, corruption, and threat.
- A world tick simulation.
- A login recap feed.
- Basic vengeance/reputation state.

### Engineering milestones

#### Milestone 1: Core simulation model
- Create data schemas for Player, Unit, Region, Node, GuildTask, Faction, StandingOrders, PassiveTag, WorldEvent, RelationshipTag, and Chronicle.
- Implement in-memory world state.
- Define tick execution order.

#### Milestone 2: World tick and consequences
- Build the 60-second world tick.
- Simulate patrols, caravans, faction drift, and node pressure.
- Write WorldEvents into a chronicle log.
- Apply actor memory and regional memory updates from event outcomes.

#### Milestone 3: Combat and passives
- Implement a lightweight 4 Hz tactical resolution loop for skirmish encounters.
- Support three passive tags with hooks into both combat and world simulation.
- Add battle results that write persistent state changes.

#### Milestone 4: Guild priorities and faction recruitment
- Create a guild task queue ordered by importance.
- Resolve limited resources against top priorities first.
- Add faction recruitment events and nation-leaning contribution values.

#### Milestone 5: Offline recap
- Aggregate event logs into major headlines, ledger changes, and critical alerts.
- Surface causation notes explaining which passive, order, or prior event caused the change.

#### Milestone 6: Playtest harness
- Add developer controls to fast-forward time.
- Simulate offline windows of 10 minutes, 1 hour, and 8 hours.
- Validate that the recap remains readable and that outcomes feel causally linked rather than random.

### Suggested MVP tech direction

A pragmatic MVP can be built with:
- TypeScript for shared simulation logic.
- A lightweight frontend, such as React or a simple web client, for the map and recap UI.
- Deterministic server-side simulation modules to keep testing reproducible.
- JSON seed data for factions, regions, passive tags, and event tables.

### Test goals

The MVP is successful if testers can say:
- “The world changed while I was gone.”
- “I understand why it changed.”
- “My earlier decisions clearly caused later events.”
- “This server would evolve differently from another server.”

### Immediate next tasks

1. Define TypeScript interfaces for all core entities.
2. Implement the world tick loop and event pipeline.
3. Create seed content for one region and two factions.
4. Build a recap UI mock that renders generated chronicle entries.
5. Add persistence and reload so an offline return can be simulated during development.
