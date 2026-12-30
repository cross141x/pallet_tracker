from flask import Flask
from .extensions import db, migrate
from .config import DevelopmentConfig, ProductionConfig, TestingConfig


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig
}


def create_app(config_name="development"):
    if config_name not in CONFIG_MAP:
        raise ValueError(f"Invalid configuration name: {config_name}. Must be one of {list(CONFIG_MAP.keys())}")

    app = Flask(__name__)
    app.config.from_object(CONFIG_MAP[config_name])

    if not app.config.get("JWT_SECRET"):
        raise RuntimeError("JWT_SECRET env var is required")
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        raise RuntimeError(f"Database URI is required for {config_name}")
    db.init_app(app)
    migrate.init_app(app, db)

    from . import models  # noqa: F401
    from .routes.auth import auth_bp
    from .routes.replens import replens_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(replens_bp)

    return app
    

