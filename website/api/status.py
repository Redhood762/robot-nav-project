from flask import Blueprint, jsonify

status_bp = Blueprint("status", __name__)


@status_bp.get("/api/status")
def robot_status():
    return jsonify(connected=False, battery=None, status="Offline", mission=None)
