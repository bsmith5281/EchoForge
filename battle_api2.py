from flask import Flask, request, jsonify
from echo_battle import EchoUnit, Legion, resolve_combat

app = Flask(__name__)


def make_legion(units_data):
    """Convert a list of dicts into a Legion object."""
    units = []
    for u in units_data:
        units.append(
            EchoUnit(
                name=u.get("name", "Unit"),
                hp=u.get("hp", 100),
                atk=u.get("atk", 10),
                spd=u.get("spd", 10),
                special=u.get("special", None),
            )
        )
    return Legion(units)


@app.route("/simulate", methods=["POST"])
def simulate():
    data = request.get_json(force=True)

    legion_a_data = data.get("legion_a", [])
    legion_b_data = data.get("legion_b", [])
    runs = int(data.get("runs", 1))

    wins1 = 0
    wins2 = 0
    sample_log = None

    for i in range(runs):
        legion_a = make_legion(legion_a_data)
        legion_b = make_legion(legion_b_data)
        winner, log = resolve_combat(legion_a, legion_b)
        if i == 0:
            sample_log = log[-20:]  # last 20 lines from first battle
        if winner == 1:
            wins1 += 1
        else:
            wins2 += 1

    return jsonify({
        "wins1": wins1,
        "wins2": wins2,
        "runs": runs,
        "sample_log": sample_log,
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
