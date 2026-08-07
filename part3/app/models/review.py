"""Review model."""

from app.extensions import db
from app.models.base_model import BaseModel


class Review(BaseModel, db.Model):
    """Represent a user's review of a place."""

    __tablename__ = "reviews"

    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    user_id = db.Column(
        db.String(36),
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    place_id = db.Column(
        db.String(36),
        db.ForeignKey("places.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    user = db.relationship("User", back_populates="reviews")
    place = db.relationship("Place", back_populates="reviews")

    __table_args__ = (
        db.UniqueConstraint("user_id", "place_id", name="uq_review_user_place"),
    )

    def __init__(self, text, rating, user_id, place_id):
        self.text = self.validate_text(text)
        self.rating = self.validate_rating(rating)
        self.user_id = user_id
        self.place_id = place_id

    @staticmethod
    def validate_text(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Review text is required")
        return value.strip()

    @staticmethod
    def validate_rating(value):
        try:
            value = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Rating must be an integer") from exc
        if value < 1 or value > 5:
            raise ValueError("Rating must be between 1 and 5")
        return value

    def update(self, data):
        if "text" in data:
            self.text = self.validate_text(data["text"])
        if "rating" in data:
            self.rating = self.validate_rating(data["rating"])
        self.save()

    def to_dict(self):
        return {
            "id": self.id,
            "text": self.text,
            "rating": self.rating,
            "user_id": self.user_id,
            "place_id": self.place_id,
            "created_at": self.serialize_datetime(self.created_at),
            "updated_at": self.serialize_datetime(self.updated_at)
        }
