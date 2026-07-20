from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.route("", methods=["GET"])
def health():
    """Used by the ALB target group to determine instance health."""
    return jsonify({"status": "UP", "service": "sales-analytics-api"}), 200
