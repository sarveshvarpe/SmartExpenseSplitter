from flask import Blueprint
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.analytics_service import AnalyticsService
from app.utils.helpers import success_response, error_response

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@analytics_bp.route('/monthly_spending', methods=['GET'])
@jwt_required()
def get_monthly_spending():
    user_id = get_jwt_identity()
    data = AnalyticsService.get_monthly_spending(user_id)
    return success_response(data)

@analytics_bp.route('/category_spending', methods=['GET'])
@jwt_required()
def get_category_spending():
    user_id = get_jwt_identity()
    data = AnalyticsService.get_category_spending(user_id)
    return success_response(data)
