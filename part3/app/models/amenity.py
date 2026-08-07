"""Amenity model."""

from app.extensions import db
from app.models.base_model import BaseModel
from app.models.place_amenity import place_amenity


class Amenity(BaseModel, db.Model):
    """Represent an amenity offered by a place."""

    __tablename__ = "amenities"

    name = db.Column(db.String(50), nullable=False, unique=True, index=True)

    places = db.relationship(
        "Place",
        secondary=place_amenity,
        back_populates="amenities",
        lazy=True
    )

    def __init__(self, name):
        self.name = self.validate_name(name)

    @staticmethod
    def validate_name(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Amenity name is required")
        value = value.strip()
        if len(value) > 50:
            raise ValueError("Amenity name must be 50 characters or fewer")
        return value

    def update(self, data):
        if "name" in data:
            self.name = self.validate_name(data["name"])
        self.save()

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.serialize_datetime(self.created_at),
            "updated_at": self.serialize_datetime(self.updated_at)
        }
