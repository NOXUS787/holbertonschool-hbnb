"""Common SQLAlchemy model functionality."""

from datetime import datetime, timezone
from uuid import uuid4

from app.extensions import db


def utc_now():
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class BaseModel:
    """Base class containing common entity attributes."""

    id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=utc_now,
        onupdate=utc_now
    )

    def save(self):
        """Refresh the model's update timestamp."""
        self.updated_at = utc_now()

    def update(self, data):
        """Update allowed attributes from a dictionary."""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()

    @staticmethod
    def serialize_datetime(value):
        """Serialize a datetime value safely."""
        return value.isoformat() if value else None
