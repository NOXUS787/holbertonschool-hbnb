from app.models.base_model import BaseModel


class Amenity(BaseModel):
    """Represents an amenity that can be associated with a Place."""

    def __init__(self, name, description=""):
        super().__init__()
        self.name = self._validate_name(name)
        self.description = description or ""

    @staticmethod
    def _validate_name(name):
        if not name or not isinstance(name, str) or len(name) > 50:
            raise ValueError("Amenity name is required and must be <= 50 characters")
        return name

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
