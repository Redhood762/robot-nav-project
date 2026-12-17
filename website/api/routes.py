from flask import Blueprint, jsonify, request

from services.route_service import delete_route, get_routes, save_route

routes_bp = Blueprint("routes", __name__)


@routes_bp.get("/api/routes")
def list_routes():
    return jsonify(get_routes())


@routes_bp.delete("/api/routes/<route_name>")
def remove_route(route_name):
    try:
        if delete_route(route_name):
            return jsonify(success=True)
    except ValueError as error:
        return jsonify(success=False, message=str(error)), 400
    return jsonify(success=False, message="Route not found."), 404


@routes_bp.post("/api/routes/start")
def start_route_recording():
    data = request.get_json(silent=True)
    name = data.get("route_name") if isinstance(data, dict) else None
    try:
        save_route(name.strip() if isinstance(name, str) else name)
    except ValueError as error:
        return jsonify(success=False, message=str(error)), 400
    except FileExistsError:
        return jsonify(success=False, message="That route name already exists."), 409
    return jsonify(success=True, message="Route draft saved.")
