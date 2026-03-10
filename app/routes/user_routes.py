from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.user_service import UserService, FriendService
from app.utils.helpers import success_response, error_response

user_bp = Blueprint('user', __name__, url_prefix='/api/users')

@user_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    user_id = get_jwt_identity()
    user = UserService.get_user_by_id(user_id)
    if not user:
        return error_response("User not found", 404)
    return success_response({"id": user.id, "name": user.name, "email": user.email})

@user_bp.route('/search', methods=['GET'])
@jwt_required()
def search_users():
    query = request.args.get('q', '')
    user_id = get_jwt_identity()
    users = UserService.search_users(query, user_id)
    data = [{"id": u.id, "name": u.name, "email": u.email} for u in users]
    return success_response(data)

@user_bp.route('/friends', methods=['GET'])
@jwt_required()
def get_friends():
    user_id = get_jwt_identity()
    friends = FriendService.get_friends(user_id)
    data = [{"id": f.id, "name": f.name, "email": f.email} for f in friends]
    return success_response(data)

@user_bp.route('/friends/add', methods=['POST'])
@jwt_required()
def add_friend():
    user_id = get_jwt_identity()
    friend_id = request.json.get('friend_id')
    friend, msg = FriendService.add_friend(user_id, friend_id)
    if not friend:
        return error_response(msg, 400)
    return success_response(None, msg, 201)
