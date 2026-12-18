from .auth import auth as auth_blueprint
from .recipes import recipes as recipes_blueprint


def register_endpoints(app):
    app.register_blueprint(auth_blueprint)
    app.register_blueprint(recipes_blueprint)