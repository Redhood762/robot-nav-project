from flask import Blueprint
from flask import jsonify

from services.event_service import get_events

events_bp = Blueprint("events", __name__)


@events_bp.route("/api/events", methods=["GET"])
def list_events():

    return jsonify(get_events())