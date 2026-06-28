import requests
import json

# The URL of your local running Flask server
URL = "http://127.0.0.1:5000/sim/combat"

# Mock combat payload matching the structure expected by the server
payload = {
    "attacker_legion_name": "Vanguard Echoes",
    "attackers": [
        {"unit_id": "atk_01", "name": "Cavalry Prime", "tier": 2, "base_power": 120},
        {"unit_id": "atk_02", "name": "Skirmisher Alpha", "tier": 1, "base_power": 65}
    ],
    "defender_legion_name": "Rift Guardians",
    "defenders": [
        {"unit_id": "def_01", "name": "Sentinel Prime", "tier": 2, "base_power": 150},
        {"unit_id": "def_02", "name": "Void Drone", "tier": 1, "base_power": 45}
    ]
}

print("Sending tactical combat payload to EchoForge API...")

try:
    # Fire the POST request with the JSON data
    response = requests.post(URL, json=payload)
    
    # Check if the server responded successfully
    if response.status_code == 200:
        print("\n[SUCCESS] Simulation complete! Strategic Recap:")
        print(json.dumps(response.json(), indent=4))
    else:
        print(f"\n[SERVER ERROR] Status Code: {response.status_code}")
        print(response.text)

except requests.exceptions.ConnectionError:
    print("\n[CONNECTION ERROR] Could not connect to the server.")
    print("Make sure your Flask server is running in your other terminal window!")