"""storage.py - saving and loading the farm cooperative ledger in JSON."""
import json
import os
from models import Cooperative, Farmer


def save(coop, filename):
    payload = {
        "name": coop.name,
        "crop": coop.crop,
        "farmers": [farmer.to_dict() for farmer in coop.farmers.values()],
    }
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def load(filename, default_name="Kivu Coffee Cooperative", default_crop="Coffee"):
    if not os.path.exists(filename):
        return Cooperative(default_name, default_crop)
    try:
        with open(filename, "r", encoding="utf-8") as f:
            payload = json.load(f)
        coop = Cooperative(
            payload.get("name", default_name),
            payload.get("crop", default_crop),
        )
        for item in payload.get("farmers", []):
            coop.add_farmer(Farmer.from_dict(item))
        return coop
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return Cooperative(default_name, default_crop)
