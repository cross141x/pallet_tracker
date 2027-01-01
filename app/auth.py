from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def _error_response(code, message, status):
    return jsonify({"code": code, "message": message}), status


def require_auth(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return _error_response(
                "unauthorized", "missing or invalid Authorization header", 401
            )

        token = auth_header[len("Bearer ") :].strip()
        if not token:
            return _error_response("unauthorized", "missing bearer token", 401)

        try:
            claims = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"],
                options={"require": ["exp", "sub", "role"]},
            )
        except jwt.ExpiredSignatureError:
            return _error_response("unauthorized", "token has expired", 401)
        except jwt.InvalidTokenError:
            return _error_response("unauthorized", "invalid token", 401)

        sub = claims.get("sub")
        if isinstance(sub, bool) or not isinstance(sub, (str, int)):
            return _error_response("unauthorized", "invalid token subject", 401)
        try:
            user_id = int(sub)
        except ValueError:
            return _error_response("unauthorized", "invalid token subject", 401)

        role = claims.get("role")
        if not isinstance(role, str) or not role.strip():
            return _error_response("unauthorized", "invalid token role", 401)

        g.user_id = user_id
        g.role = role
        return view_func(*args, **kwargs)

    return wrapped


def require_role(required_role):
    """Ensure the authenticated caller has the required role, else return 403."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if getattr(g, "role", None) != required_role:
                return _error_response(
                    "forbidden", f"{required_role} access required", 403
                )
            return view_func(*args, **kwargs)

        return wrapped

    return decorator
