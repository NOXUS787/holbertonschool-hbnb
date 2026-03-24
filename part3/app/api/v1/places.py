from flask_restx import Namespace, Resource, fields
from app.services.facade import facade

ns = Namespace('places', description='Place operations')

place_model = ns.model('Place', {
    'title': fields.String(required=True),
    'description': fields.String(default=''),
    'price': fields.Float(required=True),
    'latitude': fields.Float(required=True),
    'longitude': fields.Float(required=True),
    'owner_id': fields.String(required=True)
})

@ns.route('/')
class PlaceList(Resource):
    def get(self):
        places = facade.get_all_places()
        return [p.to_dict() for p in places], 200

    @ns.expect(place_model)
    def post(self):
        data = ns.payload
        if data['price'] <= 0:
            return {'error': 'Price must be positive'}, 400
        if not (-90 <= data['latitude'] <= 90):
            return {'error': 'Invalid latitude'}, 400
        if not (-180 <= data['longitude'] <= 180):
            return {'error': 'Invalid longitude'}, 400
        place = facade.create_place(data)
        if not place:
            return {'error': 'Owner not found'}, 404
        return place.to_dict(), 201

@ns.route('/<string:place_id>')
class PlaceResource(Resource):
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {'error': 'Place not found'}, 404
        return place.to_dict(), 200

    @ns.expect(place_model)
    def put(self, place_id):
        data = ns.payload
        place = facade.update_place(place_id, data)
        if not place:
            return {'error': 'Place not found'}, 404
        return place.to_dict(), 200

@ns.route('/<string:place_id>/reviews')
class PlaceReviews(Resource):
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {'error': 'Place not found'}, 404
        reviews = facade.get_reviews_by_place(place_id)
        return [r.to_dict() for r in reviews], 200
