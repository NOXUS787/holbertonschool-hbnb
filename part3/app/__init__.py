from flask import Flask
from flask_restx import Api
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)

    api = Api(app, version='1.0', title='HBnB API',
              description='HBnB Evolution API',
              authorizations={
                  'Bearer': {
                      'type': 'apiKey',
                      'in': 'header',
                      'name': 'Authorization'
                  }
              })

    from app.api.v1 import users, places, reviews, amenities, auth
    api.add_namespace(users.ns, path='/api/v1/users')
    api.add_namespace(places.ns, path='/api/v1/places')
    api.add_namespace(reviews.ns, path='/api/v1/reviews')
    api.add_namespace(amenities.ns, path='/api/v1/amenities')
    api.add_namespace(auth.ns, path='/api/v1/auth')

    return app
