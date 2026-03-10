from .auth_routes import auth_bp
from .user_routes import user_bp
from .group_routes import group_bp
from .expense_routes import expense_bp
from .payment_routes import payment_bp
from .analytics_routes import analytics_bp
from .view_routes import view_bp

def register_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(group_bp)
    app.register_blueprint(expense_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(view_bp)
