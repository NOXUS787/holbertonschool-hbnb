#!/usr/bin/env python3
from app import create_app
from app.extensions import db
from app.models.amenity import Amenity
from app.models.user import User
from config import DevelopmentConfig


def initialize_database():
    app = create_app(DevelopmentConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()

        admin = User(
            first_name="Admin",
            last_name="HBnB",
            email="admin@hbnb.io",
            password="Admin123!",
            is_admin=True
        )

        amenities = [
            Amenity(name="WiFi"),
            Amenity(name="Swimming Pool"),
            Amenity(name="Air Conditioning")
        ]

        db.session.add(admin)
        db.session.add_all(amenities)
        db.session.commit()

        print("Database initialized successfully.")
        print("Administrator email: admin@hbnb.io")
        print("Administrator password: Admin123!")


if __name__ == "__main__":
    initialize_database()
