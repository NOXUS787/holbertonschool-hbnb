from app.models.base_model import BaseModel
from app.models.user import User
from app.models.amenity import Amenity


class Place(BaseModel):
    """Represents a property listing owned by a User."""

    def __init__(self, title, description, price, latitude, longitude, owner):
        super().__init__()
        self.title = self._validate_title(title)
        self.description = description or ""
        self.price = self._validate_price(price)
        self.latitude = self._validate_latitude(latitude)
        self.longitude = self._validate_longitude(longitude)
        self.owner = self._validate_owner(owner)
        self.reviews = []
        self.amenities = []

    @staticmethod
    def _validate_title(title):
        if not title or not isinstance(title, str) or len(title) > 100:
            raise ValueError("Title is required and must be <= 100 characters")
        return title

    @staticmethod
    def _validate_price(price):
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Price must be a non-negative number")
        return float(price)

    @staticmethod
    def _validate_latitude(latitude):
        if not isinstance(latitude, (int, float)) or not (-90.0 <= latitude <= 90.0):
            raise ValueError("Latitude must be between -90 and 90")
        return float(latitude)

    @staticmethod
    def _validate_longitude(longitude):
        if not isinstance(longitude, (int, float)) or not (-180.0 <= longitude <= 180.0):
            raise ValueError("Longitude must be between -180 and 180")
        return float(longitude)

    @staticmethod
    def _validate_owner(owner):
        if not isinstance(owner, User):
            raise ValueError("Owner must be a valid User instance")
        return owner

    def add_review(self, review):
        self.reviews.append(review)

    def add_amenity(self, amenity):
        if not isinstance(amenity, Amenity):
            raise ValueError("amenity must be a valid Amenity instance")
        if amenity not in self.amenities:
            self.amenities.append(amenity)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "owner": {
                "id": self.owner.id,
                "first_name": self.owner.first_name,
                "last_name": self.owner.last_name,
            },
            "amenities": [a.to_dict() for a in self.amenities],
            "reviews": [r.id for r in self.reviews],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
