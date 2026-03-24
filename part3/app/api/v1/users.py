from flask_restx import Namespace, Resource, fields
from app.services.facade import facade

ns = Namespace('users', description='User operations')

user_model = ns.model('User', {
    'first_name': fields.String(required=True),
    'last_name': fields.String(required=True),
    'email': fields.String(required=True),
    'password': fields.String(required=True),
    'is_admin': fields.Boolean(default=False)
})

@ns.route('/')
class UserList(Resource):
    def get(self):
        users = facade.get_all_users()
        return [u.to_dict() for u in users], 200

    @ns.expect(user_model)
    def post(self):
        data = ns.payload
        user = facade.create_user(data)
        if not user:
            return {'error': 'Email already exists'}, 409
        return user.to_dict(), 201

@ns.route('/<string:user_id>')
class UserResource(Resource):
    def get(self, user_id):
        user = facade.get_user(user_id)
        if not user:
            return {'error': 'User not found'}, 404
        return user.to_dict(), 200

    @ns.expect(user_model)
    def put(self, user_id):
        data = ns.payload
        user = facade.update_user(user_id, data)
        if not user:
            return {'error': 'User not found'}, 404
        return user.to_dict(), 200
