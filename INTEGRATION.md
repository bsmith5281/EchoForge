# EchoForge development kit v2

**Not live on GitHub.** This kit is standalone, built without reading the existing private/unavailable repository. It replaces, rather than adds on top of, the earlier world starter package; DO NOT upload both packages over one another out of order. The existing battle scripts have **not** been merged, renamed or archived. Do not overwrite the repository's existing API or requirements until dependencies have been reviewed.

## Test locally

In a cloned repo, create a branch, copy the *contents* of this folder into the clone root, and run:

```sh
python -m pip install -r requirements-world.txt
python -m pytest -q
python app_world_demo.py
```

## Python API

- GET `/api/world` returns all state
- POST `/api/world/advance` with `{"minutes": 60}` advances by 60 simulated minutes
- POST `/api/world/theft` with `{"thief_id":"bandit", "victim_id":"trader", "amount":1}` writes theft + vengeance + faction hostility
- POST `/api/world/battle-result` with `{"attacker_id":"bandit", "defender_id":"guard", "winner_id":"guard", "wounded_ids":["bandit"], "territory_changes": true}` records a **reported** battle result; it does not resolve combat
- GET `/api/recap?since=0` generates inclusive minute-based chronicle + ledger + causes with textual explanation

## Real battle integration: required manual adaptation

Find the existing authoritative combat function. When it reports an outcome, map its values into `BattleResult` and call `record_battle_result(world, result)` server-side, then persist with `save_world()`. Example:

```python
from src.battle.bridge import BattleResult, record_battle_result
from src.world.storage import save_world
# raw = YOUR_EXISTING_BATTLE_RESOLVER(...)
# result = BattleResult(attacker_id=raw.attacker_id,
#     defender_id=raw.defender_id, winner_id=raw.winner_id,
#     wounded_ids=tuple(raw.wounded_ids), region_id=raw.region_id)
# record_battle_result(world, result)
# save_world(world, 'world_state.json')
```

Keep the API's `battle-result` POST disabled or authenticated outside a local development environment. It accepts reported winners, and is **not** proof that combat occurred. Faction hostility is a numeric response, not tactical faction AI yet.

## Godot client

`godot/` is a Godot 4 project scaffold consisting of `project.godot`, `Main.tscn`, `Main.gd`. With Flask running on the local machine, import `godot/project.godot` into Godot and run the main scene. It displays nodes, actors, orders, battle-result demo button, and recaps. The node map is a text map, not an illustrated spatial map. Godot editor/executable was not available for runtime verification, so validate in Godot before a release.

## GitHub deployment checklist

1. Extract ZIP on your own computer, do not upload ZIP alone if you want source code in GitHub.
2. Clone your repo (or use GitHub Desktop). Make a feature branch. Copy files from `EchoForge_v2/` to the root of that clone, preserving folders. DO NOT delete existing files that this kit doesn't include.
3. Check conflicts with existing `src/`, routes, and imports. Keep your original `README.md` and `requirements.txt`. Resolve `.gitignore` by merging rules.
4. Run tests and launch Flask. Review your diffs, commit and push the branch, then open a pull request.
5. If virtualenv was previously tracked, untrack it with `git rm -r --cached .venv` **only after verifying it is tracked**.

JSON loader can read starter version 1 saves, with added dataclass default fields. Determinism uses SHA256-based per-minute RNG; single process only. Add concurrency safety/authentication before real deployment.
