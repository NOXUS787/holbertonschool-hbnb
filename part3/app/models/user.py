"""User model."""

import re

from app.extensions import bcrypt, db
from app.models.base_model import BaseModel

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class User(BaseModel, db.Model):
    """Represent an HBnB user."""

    __tablename__ = "users"

    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    places = db.relationship(
        "Place",
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy=True
    )
    reviews = db.relationship(
        "Review",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy=True
    )

    def __init__(self, first_name, last_name, email, password, is_admin=False):
        """Initialize a user and hash the supplied password."""
        self.first_name = self.validate_name(first_name, "First name")
        self.last_name = self.validate_name(last_name, "Last name")
        self.email = self.validate_email(email)
        self.is_admin = bool(is_admin)
        self.hash_password(password)

    @staticmethod
    def validate_name(value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} is required")
        value = value.strip()
        if len(value) > 50:
            raise ValueError(f"{field_name} must be 50 characters or fewer")
        return value

    @staticmethod
    def validate_email(value):
        if not isinstance(value, str):
            raise ValueError("A valid email is required")
        value = value.strip().lower()
        if not EMAIL_PATTERN.match(value):
            raise ValueError("A valid email is required")
        return value

    def hash_password(self, password):
        if not isinstance(password, str) or not password:
            raise ValueError("Password is required")
        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters")
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def verify_password(self, password):
        if not isinstance(password, str):
            return False
        return bcrypt.check_password_hash(self.password, password)

    def update(self, data):
        if "first_name" in data:
            self.first_name = self.validate_name(data["first_name"], "First name")
        if "last_name" in data:
            self.last_name = self.validate_name(data["last_name"], "Last name")
        if "email" in data:
            self.email = self.validate_email(data["email"])
        if "password" in data:
            self.hash_password(data["password"])
        if "is_admin" in data:
            self.is_admin = bool(data["is_admin"])
        self.save()

    def to_dict(self):
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "is_admin": self.is_admin,
            "created_at": self.serialize_datetime(self.created_at),
            "updated_at": self.serialize_datetime(self.updated_at)
        }
