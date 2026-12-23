"""Settings saved in ~/.config/sony-sync/config.json."""
import json
from pathlib import Path

CONFIG = Path.home() / ".config/sony-sync/config.json"


def load_config():
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {}


def save_config(**changes):
    config.update(changes)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(config, indent=2))


config = load_config()
