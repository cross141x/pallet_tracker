from flask import Blueprint, g, jsonify

from ..auth import require_auth

replens_bp = Blueprint("replens", __name__)


@replens_bp.get("/health")
def health():
    return {"status": "ok"}, 200


@replens_bp.get("/replens")
@require_auth
def list_replens():
    return jsonify({"user_id": g.user_id, "items": []}), 200
