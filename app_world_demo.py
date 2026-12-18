from pathlib import Path
from flask import Flask
from src.api.world_routes import world_blueprint
from src.world.demo import demo_world
from src.world.storage import load_world

SAVE_FILE = Path('world_state.json')
app = Flask(__name__)
world = load_world(SAVE_FILE) if SAVE_FILE.exists() else demo_world()
app.register_blueprint(world_blueprint(world, SAVE_FILE))

if __name__ == '__main__':
    app.run(host='127.0.0.1', debug=False)
