import pytest

from app import create_app
from app.extensions import db


@pytest.fixture()
def app():
    app=create_app({"TESTING":True,"SECRET_KEY":"test","SQLALCHEMY_DATABASE_URI":"sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS":False,"SYNTHETIC_DAYS":90,"SYNTHETIC_SEED":42,"ENERGY_TARIFF_PER_KWH":0.14})
    yield app
    with app.app_context(): db.session.remove();db.drop_all()

@pytest.fixture()
def client(app):
    return app.test_client()
