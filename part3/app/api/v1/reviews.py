from flask_restx import Namespace, Resource, fields
from app.services.facade import facade

ns = Namespace('reviews', description='Review operations')

review_model = ns.model('Review', {
    'place_id': fields.String(required=True),
    'user_id': fields.String(required=True),
    'rating': fields.Integer(required=True),
    'comment': fields.String(default='')
})

@ns.route('/')
class ReviewList(Resource):
    def get(self):
        reviews = facade.get_all_reviews()
        return [r.to_dict() for r in reviews], 200

    @ns.expect(review_model)
    def post(self):
        data = ns.payload
        review = facade.create_review(data)
        if not review:
            return {'error': 'User or Place not found'}, 404
        return review.to_dict(), 201

@ns.route('/<string:review_id>')
class ReviewResource(Resource):
    def get(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {'error': 'Review not found'}, 404
        return review.to_dict(), 200

    @ns.expect(review_model)
    def put(self, review_id):
        data = ns.payload
        review = facade.update_review(review_id, data)
        if not review:
            return {'error': 'Review not found'}, 404
        return review.to_dict(), 200

    def delete(self, review_id):
        result = facade.delete_review(review_id)
        if not result:
            return {'error': 'Review not found'}, 404
        return {'message': 'Review deleted'}, 200
