from flask import Flask
from .extensions import db, migrate

def create_app(config_name="development"):
    app = Flask(__name__)
    app.config["CONFIG_NAME"] = config_name
    app.config.setdefault("SQLALCHEMY_DATABASE_URI", "sqlite:///dev.db")
    db.init_app(app)
    migrate.init_app(app, db)

    from .routes.replens import replens_bp

    app.register_blueprint(replens_bp)

    return app
    

