"""HBnB service facade."""

from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.amenity import Amenity
from app.models.place import Place
from app.models.review import Review
from app.models.user import User
from app.persistence.repository import SQLAlchemyRepository, UserRepository


class HBnBFacade:
    def __init__(self):
        self.user_repo = UserRepository()
        self.place_repo = SQLAlchemyRepository(Place)
        self.review_repo = SQLAlchemyRepository(Review)
        self.amenity_repo = SQLAlchemyRepository(Amenity)

    def create_user(self, user_data):
        email = User.validate_email(user_data.get("email"))
        if self.user_repo.get_user_by_email(email):
            raise ValueError("Email is already registered")
        user = User(
            first_name=user_data.get("first_name"),
            last_name=user_data.get("last_name"),
            email=email,
            password=user_data.get("password"),
            is_admin=user_data.get("is_admin", False)
        )
        return self.user_repo.add(user)

    def get_user(self, user_id):
        return self.user_repo.get(user_id)

    def get_user_by_email(self, email):
        return self.user_repo.get_user_by_email(email)

    def get_all_users(self):
        return self.user_repo.get_all()

    def update_user(self, user_id, data):
        user = self.get_user(user_id)
        if not user:
            return None
        if "email" in data:
            email = User.validate_email(data["email"])
            existing = self.user_repo.get_user_by_email(email)
            if existing and existing.id != user_id:
                raise ValueError("Email is already registered")
        return self.user_repo.update(user_id, data)

    def create_amenity(self, data):
        name = Amenity.validate_name(data.get("name"))
        if self.amenity_repo.get_by_attribute("name", name):
            raise ValueError("Amenity already exists")
        return self.amenity_repo.add(Amenity(name=name))

    def get_amenity(self, amenity_id):
        return self.amenity_repo.get(amenity_id)

    def get_all_amenities(self):
        return self.amenity_repo.get_all()

    def update_amenity(self, amenity_id, data):
        if "name" in data:
            name = Amenity.validate_name(data["name"])
            existing = self.amenity_repo.get_by_attribute("name", name)
            if existing and existing.id != amenity_id:
                raise ValueError("Amenity already exists")
        return self.amenity_repo.update(amenity_id, data)

    def create_place(self, data, owner_id):
        if not self.get_user(owner_id):
            raise ValueError("Owner does not exist")
        place = Place(
            title=data.get("title"),
            description=data.get("description", ""),
            price=data.get("price"),
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            owner_id=owner_id
        )
        amenity_ids = data.get("amenities", []) or []
        if not isinstance(amenity_ids, list):
            raise ValueError("Amenities must be a list of IDs")
        for amenity_id in amenity_ids:
            amenity = self.get_amenity(amenity_id)
            if not amenity:
                raise ValueError(f"Amenity {amenity_id} does not exist")
            place.amenities.append(amenity)
        return self.place_repo.add(place)

    def get_place(self, place_id):
        return self.place_repo.get(place_id)

    def get_all_places(self):
        return self.place_repo.get_all()

    def update_place(self, place_id, data):
        place = self.get_place(place_id)
        if not place:
            return None
        amenity_ids = data.pop("amenities", None)
        place.update(data)
        if amenity_ids is not None:
            if not isinstance(amenity_ids, list):
                raise ValueError("Amenities must be a list of IDs")
            amenities = []
            for amenity_id in amenity_ids:
                amenity = self.get_amenity(amenity_id)
                if not amenity:
                    raise ValueError(f"Amenity {amenity_id} does not exist")
                amenities.append(amenity)
            place.amenities = amenities
        db.session.commit()
        return place

    def delete_place(self, place_id):
        return self.place_repo.delete(place_id)

    def create_review(self, data, user_id):
        place_id = data.get("place_id")
        place = self.get_place(place_id)
        if not place:
            raise ValueError("Place does not exist")
        if place.owner_id == user_id:
            raise ValueError("Users cannot review their own places")
        existing = db.session.execute(
            db.select(Review).where(
                Review.user_id == user_id,
                Review.place_id == place_id
            )
        ).scalar_one_or_none()
        if existing:
            raise ValueError("You have already reviewed this place")
        review = Review(
            text=data.get("text"),
            rating=data.get("rating"),
            user_id=user_id,
            place_id=place_id
        )
        try:
            return self.review_repo.add(review)
        except IntegrityError as exc:
            db.session.rollback()
            raise ValueError("You have already reviewed this place") from exc

    def get_review(self, review_id):
        return self.review_repo.get(review_id)

    def get_all_reviews(self):
        return self.review_repo.get_all()

    def get_reviews_by_place(self, place_id):
        return db.session.execute(
            db.select(Review).where(Review.place_id == place_id)
        ).scalars().all()

    def update_review(self, review_id, data):
        return self.review_repo.update(review_id, data)

    def delete_review(self, review_id):
        return self.review_repo.delete(review_id)
