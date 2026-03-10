from flask import Flask
from .config import config_by_name
from .extensions import db, migrate, bcrypt, jwt
# from .routes import register_blueprints

def create_app(config_name='dev'):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # Register models so Alembic can find them via current_app
    from app import models

    from app.routes import register_blueprints
    register_blueprints(app)

    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200

    return app
