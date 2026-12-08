import logging

from flask import Flask, jsonify, render_template, request

from .config import Config
from .extensions import db
from .routes import register_blueprints


def create_app(config_object=None):
    app = Flask(__name__, instance_relative_config=True)
    if isinstance(config_object, dict):
        app.config.from_object(Config)
        app.config.from_mapping(config_object)
    else:
        app.config.from_object(config_object or Config)
    Path = __import__("pathlib").Path
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    from . import models  # register metadata
    register_blueprints(app)

    @app.errorhandler(404)
    def not_found(error):
        if request.accept_mimetypes.best == "application/json" or request.path.startswith("/api/"):
            return jsonify({"error": {"code": "not_found", "message": "Resource not found"}}), 404
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unhandled application error")
        if request.path.startswith("/api/"):
            return jsonify({"error": {"code": "internal_error", "message": "An internal error occurred"}}), 500
        return render_template("500.html"), 500

    with app.app_context():
        db.create_all()
        from .services.data_generator import seed_if_empty
        seed_if_empty(app.config)
    logging.basicConfig(level=getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO))
    return app
