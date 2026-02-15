# EchoForge – Legion Battle Simulator (Prototype)

EchoForge is an early prototype of a strategic auto-battler / MMO concept.  
Right now it focuses on simulating battles between small "legions" of units
(Tank, DPS, Swarm, Healer, etc.) and running many fights to estimate win rates.

## Project structure

```text
EchoForge/
  src/
    echo_battle.py        # Core combat simulation and CLI menu
    battle_api.py         # Flask API exposing /simulate
    client_cli.py         # (planned) simple client that calls the API
  docs/
    design_notes.md       # High-level ideas, balance notes
  tests/
    test_battle.py        # (optional) unit tests for the sim
  assets/
    logo.png              # Project logo / icon
  requirements.txt        # Python dependencies
