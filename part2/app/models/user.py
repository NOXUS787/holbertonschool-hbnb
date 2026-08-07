import re
from app.models.base_model import BaseModel


class User(BaseModel):
    """Represents a user of the application (regular or admin)."""

    def __init__(self, first_name, last_name, email, is_admin=False):
        super().__init__()
        self.first_name = self._validate_name(first_name, "first_name")
        self.last_name = self._validate_name(last_name, "last_name")
        self.email = self._validate_email(email)
        self.is_admin = is_admin
        self.places = []

    @staticmethod
    def _validate_name(name, field_name):
        if not name or not isinstance(name, str) or len(name) > 50:
            raise ValueError(f"{field_name} is required and must be <= 50 characters")
        return name

    @staticmethod
    def _validate_email(email):
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not email or not re.match(pattern, email):
            raise ValueError("Invalid email format")
        return email

    def add_place(self, place):
        if place not in self.places:
            self.places.append(place)

    def to_dict(self):
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
