from flask import request
from flask_jwt_extended import jwt_required
from flask_restx import Namespace, Resource, fields

from app.api.v1.helpers import current_user_is_admin
from app.services import facade

api = Namespace("amenities", description="Amenity operations")
amenity_model = api.model("Amenity", {"name": fields.String(required=True)})


@api.route("/")
class AmenityList(Resource):
    def get(self):
        return [a.to_dict() for a in facade.get_all_amenities()], 200

    @jwt_required()
    @api.expect(amenity_model, validate=True)
    def post(self):
        if not current_user_is_admin():
            return {"error": "Administrator privileges are required"}, 403
        try:
            amenity = facade.create_amenity(request.get_json() or {})
            return amenity.to_dict(), 201
        except ValueError as exc:
            return {"error": str(exc)}, 400


@api.route("/<string:amenity_id>")
class AmenityResource(Resource):
    def get(self, amenity_id):
        amenity = facade.get_amenity(amenity_id)
        if not amenity:
            return {"error": "Amenity not found"}, 404
        return amenity.to_dict(), 200

    @jwt_required()
    @api.expect(amenity_model, validate=True)
    def put(self, amenity_id):
        if not current_user_is_admin():
            return {"error": "Administrator privileges are required"}, 403
        try:
            amenity = facade.update_amenity(
                amenity_id,
                request.get_json() or {}
            )
            if not amenity:
                return {"error": "Amenity not found"}, 404
            return amenity.to_dict(), 200
        except ValueError as exc:
            return {"error": str(exc)}, 400
