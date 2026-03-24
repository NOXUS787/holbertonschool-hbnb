from flask import Flask
from flask_restx import Api

def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_class)

    api = Api(app, version='1.0', title='HBnB API', description='HBnB Evolution API')

    from app.api.v1 import users, places, reviews, amenities
    api.add_namespace(users.ns, path='/api/v1/users')
    api.add_namespace(places.ns, path='/api/v1/places')
    api.add_namespace(reviews.ns, path='/api/v1/reviews')
    api.add_namespace(amenities.ns, path='/api/v1/amenities')

    return app
