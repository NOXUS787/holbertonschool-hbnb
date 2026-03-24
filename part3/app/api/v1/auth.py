from flask_restx import Namespace, Resource, fields
from flask_jwt_extended import create_access_token
from app.services.facade import facade

ns = Namespace('auth', description='Authentication operations')

login_model = ns.model('Login', {
    'email': fields.String(required=True),
    'password': fields.String(required=True)
})

@ns.route('/login')
class Login(Resource):
    @ns.expect(login_model)
    def post(self):
        data = ns.payload
        user = facade.get_user_by_email(data['email'])
        if not user or not user.verify_password(data['password']):
            return {'error': 'Invalid credentials'}, 401
        token = create_access_token(identity=str(user.id))
        return {'access_token': token}, 200
