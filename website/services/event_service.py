import json
from pathlib import Path

EVENTS_DIR = Path(__file__).resolve().parents[1] / "events"


def get_events():

    EVENTS_DIR.mkdir(exist_ok=True)

    events = []

    for file in EVENTS_DIR.glob("*.json"):

        with open(file, "r") as f:

            events.append(json.load(f))

    events.sort(
        key=lambda e: e["time"],
        reverse=True
    )

    return events