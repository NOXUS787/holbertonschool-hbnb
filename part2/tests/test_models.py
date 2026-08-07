from app.models.user import User
from app.models.place import Place
from app.models.review import Review
from app.models.amenity import Amenity


def run():
    user = User(first_name="Jane", last_name="Doe", email="jane@example.com")
    assert user.is_admin is False

    wifi = Amenity(name="Wi-Fi", description="High-speed wireless internet")

    place = Place(
        title="Cozy Cabin",
        description="A quiet place in the woods",
        price=100.0,
        latitude=37.7749,
        longitude=-122.4194,
        owner=user,
    )
    user.add_place(place)
    place.add_amenity(wifi)

    review = Review(text="Loved it!", rating=5, place=place, user=user)
    place.add_review(review)

    assert place in user.places
    assert wifi in place.amenities
    assert review in place.reviews
    assert review.user is user
    assert review.place is place

    try:
        Place(title="", description="", price=10, latitude=0, longitude=0, owner=user)
        raise AssertionError("Expected ValueError for empty title")
    except ValueError:
        pass

    try:
        Review(text="Bad rating", rating=6, place=place, user=user)
        raise AssertionError("Expected ValueError for invalid rating")
    except ValueError:
        pass

    try:
        User(first_name="Bob", last_name="Smith", email="not-an-email")
        raise AssertionError("Expected ValueError for invalid email")
    except ValueError:
        pass

    print("All model relationship and validation checks passed.")
    print(place.to_dict())


if __name__ == "__main__":
    run()
