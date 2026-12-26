from flask import Blueprint

replens_bp = Blueprint("replens", __name__)

@replens_bp.get("/health")
def health():
    return {"status": "ok"}