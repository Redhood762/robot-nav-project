import json
import re
from pathlib import Path

ROUTES_DIR = Path(__file__).resolve().parents[1] / "routes"


def route_path(name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,63}", name):
        raise ValueError("Use 1–64 letters, digits, spaces, underscores or hyphens.")
    return ROUTES_DIR / (name.lower().replace(" ", "_") + ".json")


def save_route(route_name):
    path = route_path(route_name)
    ROUTES_DIR.mkdir(exist_ok=True)
    with path.open("x") as stream:
        json.dump({"name": route_name, "status": "Draft", "waypoints": []}, stream, indent=2)


def get_routes():
    routes = []
    for path in ROUTES_DIR.glob("*.json"):
        route = json.loads(path.read_text())
        routes.append({"name": route.get("name", path.stem), "status": route.get("status", "Unknown"),
                       "waypoints": len(route.get("waypoints", []))})
    return sorted(routes, key=lambda item: item["name"])


def delete_route(route_name):
    try:
        route_path(route_name).unlink()
        return True
    except FileNotFoundError:
        return False
