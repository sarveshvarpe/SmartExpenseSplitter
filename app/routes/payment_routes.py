from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.payment_service import PaymentService
from app.utils.helpers import success_response, error_response

payment_bp = Blueprint('payment', __name__, url_prefix='/api/payments')

@payment_bp.route('/create_order', methods=['POST'])
@jwt_required()
def create_order():
    payer_id = get_jwt_identity()
    data = request.get_json()
    
    payee_id = data.get('payee_id')
    amount = data.get('amount')
    group_id = data.get('group_id')
    
    if not payee_id or not amount:
        return error_response("Missing required fields", 400)
        
    payment, order = PaymentService.create_order(payer_id, payee_id, amount, group_id)
    
    if not payment:
        return error_response(order, 400) # order contains error msg here
        
    return success_response({
        "payment_id": payment.id,
        "razorpay_order_id": order['id'],
        "amount": order['amount']
    })

@payment_bp.route('/verify', methods=['POST'])
@jwt_required()
def verify_payment():
    data = request.get_json()
    
    payment_id = data.get('payment_id')
    rzp_payment_id = data.get('razorpay_payment_id')
    rzp_signature = data.get('razorpay_signature')
    
    success, msg = PaymentService.verify_payment(payment_id, rzp_payment_id, rzp_signature)
    
    if not success:
        return error_response(msg, 400)
        
    return success_response(None, msg)
