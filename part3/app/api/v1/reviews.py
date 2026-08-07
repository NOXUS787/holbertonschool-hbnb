from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from app.api.v1.helpers import current_user_is_admin
from app.services import facade

api = Namespace("reviews", description="Review operations")

review_model = api.model(
    "Review",
    {
        "text": fields.String(required=True),
        "rating": fields.Integer(required=True),
        "place_id": fields.String(required=True)
    }
)


@api.route("/")
class ReviewList(Resource):
    def get(self):
        return [r.to_dict() for r in facade.get_all_reviews()], 200

    @jwt_required()
    @api.expect(review_model, validate=True)
    def post(self):
        try:
            review = facade.create_review(
                request.get_json() or {},
                str(get_jwt_identity())
            )
            return review.to_dict(), 201
        except ValueError as exc:
            return {"error": str(exc)}, 400


@api.route("/<string:review_id>")
class ReviewResource(Resource):
    def get(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        return review.to_dict(), 200

    @jwt_required()
    def put(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        current_user_id = str(get_jwt_identity())
        if review.user_id != current_user_id and not current_user_is_admin():
            return {"error": "Unauthorized action"}, 403
        try:
            updated = facade.update_review(
                review_id,
                request.get_json() or {}
            )
            return updated.to_dict(), 200
        except ValueError as exc:
            return {"error": str(exc)}, 400

    @jwt_required()
    def delete(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        current_user_id = str(get_jwt_identity())
        if review.user_id != current_user_id and not current_user_is_admin():
            return {"error": "Unauthorized action"}, 403
        facade.delete_review(review_id)
        return "", 204


@api.route("/places/<string:place_id>")
class PlaceReviewList(Resource):
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        return [
            review.to_dict()
            for review in facade.get_reviews_by_place(place_id)
        ], 200
