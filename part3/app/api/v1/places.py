from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from app.api.v1.helpers import current_user_is_admin
from app.services import facade

api = Namespace("places", description="Place operations")

place_model = api.model(
    "Place",
    {
        "title": fields.String(required=True),
        "description": fields.String(required=False),
        "price": fields.Float(required=True),
        "latitude": fields.Float(required=True),
        "longitude": fields.Float(required=True),
        "amenities": fields.List(fields.String, required=False)
    }
)


@api.route("/")
class PlaceList(Resource):
    def get(self):
        return [p.to_dict() for p in facade.get_all_places()], 200

    @jwt_required()
    @api.expect(place_model, validate=True)
    def post(self):
        try:
            place = facade.create_place(
                request.get_json() or {},
                str(get_jwt_identity())
            )
            return place.to_dict(), 201
        except ValueError as exc:
            return {"error": str(exc)}, 400


@api.route("/<string:place_id>")
class PlaceResource(Resource):
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        return place.to_dict(), 200

    @jwt_required()
    def put(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        current_user_id = str(get_jwt_identity())
        if place.owner_id != current_user_id and not current_user_is_admin():
            return {"error": "Unauthorized action"}, 403
        try:
            updated = facade.update_place(
                place_id,
                dict(request.get_json() or {})
            )
            return updated.to_dict(), 200
        except ValueError as exc:
            return {"error": str(exc)}, 400

    @jwt_required()
    def delete(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        current_user_id = str(get_jwt_identity())
        if place.owner_id != current_user_id and not current_user_is_admin():
            return {"error": "Unauthorized action"}, 403
        facade.delete_place(place_id)
        return "", 204
