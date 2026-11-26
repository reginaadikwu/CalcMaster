"""CalcMaster Flask application factory."""

import secrets

from flask import Flask
from flask_wtf.csrf import CSRFProtect

from config import DevelopmentConfig, ProductionConfig, TestingConfig
from database import initialize_database


csrf = CSRFProtect()


def create_app(config_object=None):
    """Create and configure the CalcMaster Flask application."""

    app = Flask(__name__)

    # Select application configuration.
    if config_object is None:
        config_object = DevelopmentConfig

    app.config.from_object(config_object)

    # Ensure a secure secret key exists.
    if not app.config.get("SECRET_KEY"):
        if app.config.get("TESTING"):
            app.config["SECRET_KEY"] = "calcmaster-test-secret"
        elif app.config.get("DEBUG"):
            app.config["SECRET_KEY"] = secrets.token_hex(32)
        else:
            raise RuntimeError(
                "SECRET_KEY must be configured in production."
            )

    # Enable CSRF protection.
    csrf.init_app(app)

    # Initialize the database.
    initialize_database()

    # Register application routes.
    from web.routes import register_routes

    register_routes(app)

    return app
