from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.group_service import GroupService
from app.utils.helpers import success_response, error_response

group_bp = Blueprint('group', __name__, url_prefix='/api/groups')

@group_bp.route('/', methods=['GET'])
@jwt_required()
def get_groups():
    user_id = get_jwt_identity()
    groups = GroupService.get_user_groups(user_id)
    data = [{"id": g.id, "name": g.name, "description": g.description} for g in groups]
    return success_response(data)

@group_bp.route('/', methods=['POST'])
@jwt_required()
def create_group():
    user_id = get_jwt_identity()
    data = request.get_json()
    group, msg = GroupService.create_group(data.get('name'), data.get('description'), user_id)
    if not group:
        return error_response(msg, 400)
        
    # Optional: add other members immediately
    members = data.get('members', [])
    for m_id in members:
        GroupService.add_member(group.id, m_id)
        
    return success_response({"id": group.id}, msg, 201)

@group_bp.route('/<int:group_id>', methods=['GET'])
@jwt_required()
def get_group(group_id):
    group = GroupService.get_group_details(group_id)
    if not group:
        return error_response("Group not found", 404)
        
    members = [{"id": m.user.id, "name": m.user.name} for m in group.members]
    expenses = [{"id": e.id, "description": e.description, "amount": float(e.amount)} for e in group.expenses]
    
    data = {
        "id": group.id,
        "name": group.name,
        "description": group.description,
        "members": members,
        "expenses": expenses
    }
    return success_response(data)

@group_bp.route('/<int:group_id>/members', methods=['POST'])
@jwt_required()
def add_member(group_id):
    user_id = request.json.get('user_id')
    member, msg = GroupService.add_member(group_id, user_id)
    if not member:
        return error_response(msg, 400)
    return success_response(None, msg, 201)
