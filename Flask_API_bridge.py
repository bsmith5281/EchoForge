from flask import Flask, request, jsonify
import random
# ... (full code from previous battle engine)

@app.route('/simulate', methods=['POST'])
def simulate():
    data = request.json
    legion_a_data = data['legion_a']  # e.g., [{"name":"Tankor","hp":150,"atk":20,"spd":5,"special":"shield"}]
    legion_b_data = data['legion_b']
    
    # Parse to units/legions...
    winner, log = resolve_combat(legion_a, legion_b)
    return jsonify({"winner": winner, "log": log[-20:]})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
