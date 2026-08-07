from flask import request
from flask_jwt_extended import create_access_token
from flask_restx import Namespace, Resource, fields

from app.services import facade

api = Namespace("auth", description="Authentication operations")

login_model = api.model(
    "Login",
    {
        "email": fields.String(required=True),
        "password": fields.String(required=True)
    }
)


@api.route("/login")
class LoginResource(Resource):
    @api.expect(login_model, validate=True)
    def post(self):
        data = request.get_json() or {}
        user = facade.get_user_by_email(data.get("email", ""))
        if not user or not user.verify_password(data.get("password", "")):
            return {"error": "Invalid email or password"}, 401
        token = create_access_token(
            identity=user.id,
            additional_claims={"is_admin": user.is_admin}
        )
        return {"access_token": token, "user": user.to_dict()}, 200
