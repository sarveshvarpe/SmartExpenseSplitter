from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.expense_service import ExpenseService
from app.services.balance_service import BalanceService
from app.utils.helpers import success_response, error_response
from app.services.ocr_service import OCRService
import os

expense_bp = Blueprint('expense', __name__, url_prefix='/api/expenses')

@expense_bp.route('/', methods=['POST'])
@jwt_required()
def create_expense():
    data = request.get_json()
    # Override payer_id if not provided, else check permission
    if not data.get('payer_id'):
        data['payer_id'] = get_jwt_identity()
        
    expense, msg = ExpenseService.create_expense(data)
    if not expense:
        return error_response(msg, 400)
    return success_response({"id": expense.id}, msg, 201)

@expense_bp.route('/balances/me', methods=['GET'])
@jwt_required()
def get_my_balances():
    user_id = get_jwt_identity()
    group_id = request.args.get('group_id', type=int)
    
    balances = BalanceService.get_balances_for_user(user_id, group_id)
    
    owes = [{"to_user_id": b.user_id_to, "to_user_name": b.user_to.name, "amount": float(b.amount), "group_id": b.group_id} for b in balances['user_owes']]
    owed = [{"from_user_id": b.user_id_from, "from_user_name": b.user_from.name, "amount": float(b.amount), "group_id": b.group_id} for b in balances['user_is_owed']]
    
    return success_response({"owes": owes, "is_owed": owed})

@expense_bp.route('/groups/<int:group_id>/optimize', methods=['POST'])
@jwt_required()
def optimize_balances(group_id):
    success, msg = BalanceService.optimize_group_balances(group_id)
    if not success:
        return error_response(msg, 400)
    return success_response(None, msg)

@expense_bp.route('/ocr', methods=['POST'])
@jwt_required()
def upload_receipt():
    if 'receipt' not in request.files:
        return error_response("No receipt image part", 400)
        
    file = request.files['receipt']
    if file.filename == '':
        return error_response("No selected file", 400)
        
    # In production, save to S3 or secure temp folder
    temp_path = f"/tmp/{file.filename}"
    file.save(temp_path)
    
    data, msg = OCRService.process_receipt(temp_path)
    
    # Cleanup temp
    if os.path.exists(temp_path):
        os.remove(temp_path)
        
    if not data:
        return error_response(msg, 400)
        
    return success_response(data, msg)
