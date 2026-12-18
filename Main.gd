extends Control

const BASE_URL := "http://127.0.0.1:5000"
var output: RichTextLabel
var status: Label
var amount: SpinBox
var since: SpinBox
var attacker: OptionButton
var defender: OptionButton
var actors: Array = []

func _ready() -> void:
    var layout := VBoxContainer.new()
    layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
    add_child(layout)
    var heading := Label.new()
    heading.text = "EchoForge | Node Map, Orders, Chronicle"
    layout.add_child(heading)
    var controls := HBoxContainer.new()
    layout.add_child(controls)
    amount = SpinBox.new()
    amount.min_value = 1
    amount.max_value = 480
    amount.value = 10
    controls.add_child(amount)
    _button(controls, "Advance", _advance)
    since = SpinBox.new()
    since.min_value = 0
    controls.add_child(since)
    _button(controls, "Recap Since", _recap)
    _button(controls, "Refresh Map", _world)
    var battle_controls := HBoxContainer.new()
    layout.add_child(battle_controls)
    attacker = OptionButton.new()
    defender = OptionButton.new()
    battle_controls.add_child(attacker)
    battle_controls.add_child(defender)
    _button(battle_controls, "Demo Battle: Attacker Wins", _battle)
    status = Label.new()
    layout.add_child(status)
    output = RichTextLabel.new()
    output.size_flags_vertical = Control.SIZE_EXPAND_FILL
    layout.add_child(output)
    _world()

func _button(parent: Control, label: String, callback: Callable) -> void:
    var b := Button.new()
    b.text = label
    b.pressed.connect(callback)
    parent.add_child(b)

func _request(path: String, verb: int = HTTPClient.METHOD_GET, payload: Dictionary = {}) -> void:
    var req := HTTPRequest.new()
    add_child(req)
    req.request_completed.connect(func(_result: int, code: int, _headers: PackedStringArray, body: PackedByteArray):
        var data = JSON.parse_string(body.get_string_from_utf8())
        if code < 200 or code >= 300 or not (data is Dictionary):
            status.text = "HTTP %s: %s" % [code, body.get_string_from_utf8()]
        elif path.begins_with("/api/world") and verb == HTTPClient.METHOD_GET:
            _show_world(data)
        elif path.begins_with("/api/recap"):
            _show_recap(data)
        else:
            status.text = "Order accepted. Refreshing world and recap."
            _world()
            _recap()
        req.queue_free()
    )
    var headers := PackedStringArray(["Content-Type: application/json"])
    var err := req.request(BASE_URL + path, headers, verb, JSON.stringify(payload))
    if err != OK:
        status.text = "Could not connect to API: %d" % err
        req.queue_free()

func _world() -> void:
    _request("/api/world")

func _recap() -> void:
    _request("/api/recap?since=%d" % int(since.value))

func _advance() -> void:
    _request("/api/world/advance", HTTPClient.METHOD_POST, {"minutes": int(amount.value)})

func _battle() -> void:
    if attacker.item_count < 2 or attacker.selected < 0 or defender.selected < 0:
        status.text = "Select combatants first"
        return
    var a := attacker.get_item_metadata(attacker.selected)
    var d := defender.get_item_metadata(defender.selected)
    if a == d:
        status.text = "Choose different combatants"
        return
    _request("/api/world/battle-result", HTTPClient.METHOD_POST, {"attacker_id": a, "defender_id": d, "winner_id": a, "wounded_ids": [d], "territory_changes": true})

func _show_world(data: Dictionary) -> void:
    var lines := PackedStringArray(["Minute: %d" % int(data.get("minute", 0)), "NODE MAP"])
    var nodes: Dictionary = data.get("nodes", {})
    var world_actors: Dictionary = data.get("actors", {})
    attacker.clear()
    defender.clear()
    var count := 0
    for key in world_actors:
        var a: Dictionary = world_actors[key]
        attacker.add_item(a.get("name", key))
        defender.add_item(a.get("name", key))
        attacker.set_item_metadata(count, key)
        defender.set_item_metadata(count, key)
        count += 1
    if count > 1:
        defender.select(1)
    for key in nodes:
        var node: Dictionary = nodes[key]
        lines.append("%s (%s) | supplies: %d | connects: %s" % [node.get("name", key), node.get("region_id", ""), int(node.get("supplies", 0)), str(node.get("neighbors", []))])
    lines.append("ACTORS")
    for key in world_actors:
        var a: Dictionary = world_actors[key]
        lines.append("%s at %s | wounds %d" % [a.get("name", key), nodes.get(a.get("node_id", ""), {}).get("name", "?"), int(a.get("wounds", 0))])
    output.text = "\n".join(lines)
    status.text = "World loaded"

func _show_recap(data: Dictionary) -> void:
    var lines := PackedStringArray(["CHRONICLE", str(data.get("summary", ""))])
    for item in data.get("headlines", []):
        lines.append("[%d] %s" % [int(item.get("minute", 0)), item.get("text", "")])
    lines.append("CAUSES")
    for item in data.get("causes", []):
        lines.append("%s because %s" % [item.get("event_id", ""), item.get("because", "")])
    lines.append("LEDGER")
    for item in data.get("ledger", []):
        lines.append("%s: %s" % [item.get("event_id", ""), JSON.stringify(item.get("changes", {}))])
    output.text = "\n".join(lines)
