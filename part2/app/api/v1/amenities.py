from flask_restx import Namespace, Resource, fields
from app.services.facade import facade

ns = Namespace('amenities', description='Amenity operations')

amenity_model = ns.model('Amenity', {
    'name': fields.String(required=True),
    'description': fields.String(default='')
})

@ns.route('/')
class AmenityList(Resource):
    def get(self):
        amenities = facade.get_all_amenities()
        return [a.to_dict() for a in amenities], 200

    @ns.expect(amenity_model)
    def post(self):
        data = ns.payload
        amenity = facade.create_amenity(data)
        return amenity.to_dict(), 201

@ns.route('/<string:amenity_id>')
class AmenityResource(Resource):
    def get(self, amenity_id):
        amenity = facade.get_amenity(amenity_id)
        if not amenity:
            return {'error': 'Amenity not found'}, 404
        return amenity.to_dict(), 200

    @ns.expect(amenity_model)
    def put(self, amenity_id):
        data = ns.payload
        amenity = facade.update_amenity(amenity_id, data)
        if not amenity:
            return {'error': 'Amenity not found'}, 404
        return amenity.to_dict(), 200
