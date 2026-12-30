from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User

auth_bp = Blueprint("auth", __name__)


def _error_response(code, message, status):
    return jsonify({"code": code, "message": message}), status


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error_response("validation_error", "JSON body is required", 400)

    raw_username = data.get("username")
    raw_password = data.get("password")
    if not isinstance(raw_username, str) or not isinstance(raw_password, str):
        return _error_response(
            "validation_error", "username and password must be strings", 400
        )

    username = raw_username.strip()
    if not username or not raw_password:
        return _error_response(
            "validation_error", "username and password are required", 400
        )

    if len(username) < 3 or len(username) > 80:
        return _error_response(
            "validation_error", "username must be between 3 and 80 characters", 400
        )

    if len(raw_password) < 8 or len(raw_password) > 128:
        return _error_response(
            "validation_error", "password must be between 8 and 128 characters", 400
        )

    if User.query.filter_by(username=username).first() is not None:
        return _error_response("conflict", "username already exists", 409)

    user = User(
        username=username,
        password_hash=generate_password_hash(raw_password),
    )
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return _error_response("conflict", "username already exists", 409)

    return (
        jsonify(
            {
                "id": user.id,
                "username": user.username,
                "created_at": user.created_at.isoformat() if user.created_at else None,
            }
        ),
        201,
    )
