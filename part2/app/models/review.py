from app.models.base_model import BaseModel
from app.models.user import User
from app.models.place import Place


class Review(BaseModel):
    """Represents a review left by a User for a Place."""

    def __init__(self, text, rating, place, user):
        super().__init__()
        self.text = self._validate_text(text)
        self.rating = self._validate_rating(rating)
        self.place = self._validate_place(place)
        self.user = self._validate_user(user)

    @staticmethod
    def _validate_text(text):
        if not text or not isinstance(text, str):
            raise ValueError("Review text is required")
        return text

    @staticmethod
    def _validate_rating(rating):
        if not isinstance(rating, int) or not (1 <= rating <= 5):
            raise ValueError("Rating must be an integer between 1 and 5")
        return rating

    @staticmethod
    def _validate_place(place):
        if not isinstance(place, Place):
            raise ValueError("place must be a valid Place instance")
        return place

    @staticmethod
    def _validate_user(user):
        if not isinstance(user, User):
            raise ValueError("user must be a valid User instance")
        return user

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "rating": self.rating,
            "place_id": self.place.id,
            "user_id": self.user.id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
