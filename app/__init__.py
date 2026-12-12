from flask import Flask, jsonify

from app.config import config_by_name
from app.extensions import db, migrate, cache, limiter
from app.middleware import load_current_user
from app.services import ServiceError
from app.models import Recipe, User


def handle_service_error(error):
    return jsonify({"error": error.message}), error.status


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    app.before_request(load_current_user)
    app.register_error_handler(ServiceError, handle_service_error)

    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    return app