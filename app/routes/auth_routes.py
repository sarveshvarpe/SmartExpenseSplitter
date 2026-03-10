from flask import Blueprint, request
from app.services.auth_service import AuthService
from app.utils.helpers import success_response, error_response

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    user, msg = AuthService.register_user(data)
    if not user:
        return error_response(msg, 400)
    return success_response({"id": user.id, "email": user.email}, msg, 201)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    result, msg = AuthService.login_user(data)
    # If 2FA is required, we still return 200 but checking payload structure handles it client side
    if result is None:
        return error_response(msg, 401)
    return success_response(result, msg, 200)

@auth_bp.route('/2fa/verify', methods=['POST'])
def verify_login():
    data = request.get_json()
    result, msg = AuthService.verify_2fa_login(data)
    if not result:
        return error_response(msg, 401)
    return success_response(result, msg, 200)

from flask_jwt_extended import jwt_required, get_jwt_identity

@auth_bp.route('/2fa/setup', methods=['GET'])
@jwt_required()
def setup_2fa():
    current_user_id = get_jwt_identity()
    result, msg = AuthService.setup_2fa(current_user_id)
    if not result:
        return error_response(msg, 400)
    return success_response(result, msg, 200)

@auth_bp.route('/2fa/enable', methods=['POST'])
@jwt_required()
def enable_2fa():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    result, msg = AuthService.enable_2fa(current_user_id, data)
    if not result:
        return error_response(msg, 400)
    return success_response(result, msg, 200)
    
@auth_bp.route('/2fa/disable', methods=['POST'])
@jwt_required()
def disable_2fa():
    current_user_id = get_jwt_identity()
    result, msg = AuthService.disable_2fa(current_user_id)
    if not result:
        return error_response(msg, 400)
    return success_response(result, msg, 200)
