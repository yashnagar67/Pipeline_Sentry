import json
import os

# DB_FILE = "active_incidents.json"

def load_incidents(DB_FILE:str= "active_incidents.json") -> dict:
    """Reads the active incident registry from the local JSON file."""
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_incidents(data: dict,DB_FILE:str= "active_incidents.json"):
    """Writes the updated incident registry state back to the disk."""
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)