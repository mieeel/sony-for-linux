"""Settings saved in ~/.config/sony-for-linux/config.json."""
import json
from pathlib import Path

CONFIG = Path.home() / ".config/sony-for-linux/config.json"
OLD_CONFIG = Path.home() / ".config/sony-sync/config.json"  # name before 1.0


def load_config():
    for path in (CONFIG, OLD_CONFIG):
        try:
            return json.loads(path.read_text())
        except (OSError, ValueError):
            pass
    return {}


def save_config(**changes):
    config.update(changes)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(config, indent=2))


config = load_config()
