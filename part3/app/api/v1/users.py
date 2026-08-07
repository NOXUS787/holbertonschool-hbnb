from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields

from app.api.v1.helpers import current_user_is_admin
from app.services import facade

api = Namespace("users", description="User operations")

user_registration_model = api.model(
    "UserRegistration",
    {
        "first_name": fields.String(required=True),
        "last_name": fields.String(required=True),
        "email": fields.String(required=True),
        "password": fields.String(required=True)
    }
)

admin_user_model = api.inherit(
    "AdminUser",
    user_registration_model,
    {"is_admin": fields.Boolean(required=False)}
)


@api.route("/")
class UserList(Resource):
    @api.expect(user_registration_model, validate=True)
    def post(self):
        try:
            data = request.get_json() or {}
            safe_data = {
                "first_name": data.get("first_name"),
                "last_name": data.get("last_name"),
                "email": data.get("email"),
                "password": data.get("password"),
                "is_admin": False
            }
            user = facade.create_user(safe_data)
            return user.to_dict(), 201
        except ValueError as exc:
            return {"error": str(exc)}, 400

    def get(self):
        return [user.to_dict() for user in facade.get_all_users()], 200


@api.route("/admin")
class AdminUserCreation(Resource):
    @jwt_required()
    @api.expect(admin_user_model, validate=True)
    def post(self):
        if not current_user_is_admin():
            return {"error": "Administrator privileges are required"}, 403
        try:
            user = facade.create_user(request.get_json() or {})
            return user.to_dict(), 201
        except ValueError as exc:
            return {"error": str(exc)}, 400


@api.route("/<string:user_id>")
class UserResource(Resource):
    def get(self, user_id):
        user = facade.get_user(user_id)
        if not user:
            return {"error": "User not found"}, 404
        return user.to_dict(), 200

    @jwt_required()
    def put(self, user_id):
        current_user_id = str(get_jwt_identity())
        is_admin = current_user_is_admin()
        if current_user_id != user_id and not is_admin:
            return {"error": "Unauthorized action"}, 403

        data = request.get_json() or {}
        if not is_admin:
            forbidden = {"email", "password", "is_admin"}
            if forbidden.intersection(data):
                return {
                    "error": (
                        "Regular users cannot update email, password, "
                        "or administrator status"
                    )
                }, 403
            data = {
                key: value for key, value in data.items()
                if key in {"first_name", "last_name"}
            }

        try:
            user = facade.update_user(user_id, data)
            if not user:
                return {"error": "User not found"}, 404
            return user.to_dict(), 200
        except ValueError as exc:
            return {"error": str(exc)}, 400
