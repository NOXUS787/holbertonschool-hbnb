"""Place model."""

from app.extensions import db
from app.models.base_model import BaseModel
from app.models.place_amenity import place_amenity


class Place(BaseModel, db.Model):
    """Represent a place listed by a user."""

    __tablename__ = "places"

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    owner_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    owner = db.relationship("User", back_populates="places")
    reviews = db.relationship(
        "Review",
        back_populates="place",
        cascade="all, delete-orphan",
        lazy=True
    )
    amenities = db.relationship(
        "Amenity",
        secondary=place_amenity,
        back_populates="places",
        lazy=True
    )

    def __init__(self, title, description, price, latitude, longitude, owner_id):
        self.title = self.validate_title(title)
        self.description = description or ""
        self.price = self.validate_price(price)
        self.latitude = self.validate_latitude(latitude)
        self.longitude = self.validate_longitude(longitude)
        self.owner_id = owner_id

    @staticmethod
    def validate_title(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Title is required")
        value = value.strip()
        if len(value) > 100:
            raise ValueError("Title must be 100 characters or fewer")
        return value

    @staticmethod
    def validate_price(value):
        try:
            value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Price must be a number") from exc
        if value < 0:
            raise ValueError("Price must be zero or greater")
        return value

    @staticmethod
    def validate_latitude(value):
        try:
            value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Latitude must be a number") from exc
        if not -90 <= value <= 90:
            raise ValueError("Latitude must be between -90 and 90")
        return value

    @staticmethod
    def validate_longitude(value):
        try:
            value = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Longitude must be a number") from exc
        if not -180 <= value <= 180:
            raise ValueError("Longitude must be between -180 and 180")
        return value

    def update(self, data):
        if "title" in data:
            self.title = self.validate_title(data["title"])
        if "description" in data:
            self.description = data["description"] or ""
        if "price" in data:
            self.price = self.validate_price(data["price"])
        if "latitude" in data:
            self.latitude = self.validate_latitude(data["latitude"])
        if "longitude" in data:
            self.longitude = self.validate_longitude(data["longitude"])
        self.save()

    def to_dict(self, include_relationships=True):
        result = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "owner_id": self.owner_id,
            "created_at": self.serialize_datetime(self.created_at),
            "updated_at": self.serialize_datetime(self.updated_at)
        }
        if include_relationships:
            result["owner"] = self.owner.to_dict() if self.owner else None
            result["amenities"] = [a.to_dict() for a in self.amenities]
            result["reviews"] = [r.to_dict() for r in self.reviews]
        return result
