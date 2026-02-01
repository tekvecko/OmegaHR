
import json, os
CONFIG_PATH = os.path.expanduser("~/OmegaCore/omega_config.json")
def load():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, 'r') as f: return json.load(f)
    return {}
