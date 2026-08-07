from flask import Flask
from flask_restx import Api


def create_app():
    app = Flask(__name__)
    api = Api(app, version='1.0', title='HBnB Evolution API',
              description='HBnB Evolution REST API', doc='/api/v1/')

    # Namespaces will be registered here as they're implemented
    # from app.api.v1.users import api as users_ns
    # api.add_namespace(users_ns, path='/api/v1/users')

    return app
