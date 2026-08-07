"""HBnB Flask application factory."""

from flask import Flask
from flask_cors import CORS

from app.api.v1 import api
from app.extensions import bcrypt, db, jwt
from config import DevelopmentConfig


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    api.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    with app.app_context():
        from app.models import Amenity, Place, Review, User
        _ = (Amenity, Place, Review, User)
        db.create_all()

    return app
