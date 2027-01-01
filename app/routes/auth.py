from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta, timezone
import jwt
from flask import Blueprint, current_app, g, jsonify, request

from ..auth import require_auth, require_role
from ..extensions import db
from ..models import User

auth_bp = Blueprint("auth", __name__)
ALLOWED_PROFILE_FIELDS = {"username"}


def _error_response(code, message, status):
    return jsonify({"code": code, "message": message}), status


def _user_to_dict(user, include_role=False):
    """Return public user profile fields without exposing password_hash."""
    data = {
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }
    if include_role:
        data["role"] = user.role
    return data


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

    return jsonify(_user_to_dict(user)), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _error_response("validation_error", "JSON body is required", 400)
    
    raw_username = data.get("username")
    raw_password = data.get("password")
    if not isinstance(raw_username, str) or not isinstance(raw_password, str):
        return _error_response("validation_error", "username and password must be strings", 400)
    
    username = raw_username.strip()
    if not username or not raw_password:
        return _error_response(
            "validation_error", "username and password are required", 400
        )

    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(raw_password):
        return _error_response("unauthorized", "invalid username or password", 401)

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": now + timedelta(seconds=current_app.config["JWT_EXPIRES_SECONDS"]),
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config["JWT_ALG"],
    )
    return jsonify({"token": token}), 200


@auth_bp.get("/me")
@require_auth
def me():
    user = db.session.get(User, g.user_id)
    if user is None:
        return _error_response("not_found", "user not found", 404)
    return jsonify(_user_to_dict(user)), 200


@auth_bp.patch("/me")
@require_auth
def update_me():
    user = db.session.get(User, g.user_id)
    if user is None:
        return _error_response("not_found", "user not found", 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return _error_response("validation_error", "JSON body is required", 400)

    disallowed = sorted(set(data.keys()) - ALLOWED_PROFILE_FIELDS)
    if disallowed:
        return _error_response(
            "validation_error",
            f"unsupported fields: {', '.join(disallowed)}",
            400,
        )

    raw_username = data.get("username")
    if not isinstance(raw_username, str):
        return _error_response("validation_error", "username must be a string", 400)

    username = raw_username.strip()
    if len(username) < 3 or len(username) > 80:
        return _error_response(
            "validation_error", "username must be between 3 and 80 characters", 400
        )

    existing = User.query.filter(
        User.username == username, User.id != user.id
    ).first()
    if existing is not None:
        return _error_response("conflict", "username already exists", 409)

    user.username = username
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return _error_response("conflict", "username already exists", 409)

    return jsonify(_user_to_dict(user)), 200


@auth_bp.get("/admin/users")
@require_auth
@require_role("admin")
def list_users_admin():
    users = User.query.order_by(User.id).all()
    return jsonify({"users": [_user_to_dict(u, include_role=True) for u in users]}), 200
