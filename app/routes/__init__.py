from .api import bp as api_bp
from .main import bp as main_bp


def register_blueprints(app):
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
