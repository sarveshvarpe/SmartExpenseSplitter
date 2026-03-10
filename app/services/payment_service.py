import razorpay
import os
from app.models import Payment, Balance
from app.extensions import db

# Initialize Razorpay client
razorpay_client = razorpay.Client(
    auth=(os.environ.get('RAZORPAY_KEY_ID', 'test_key'), 
          os.environ.get('RAZORPAY_KEY_SECRET', 'test_secret'))
)

class PaymentService:
    @staticmethod
    def create_order(payer_id, payee_id, amount, group_id=None):
        """
        Creates a Razorpay order and a local pending payment record.
        """
        # Razorpay expects amount in paise (multiply by 100)
        amount_paise = int(float(amount) * 100)
        
        data = {
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": "1"
        }
        
        try:
            razorpay_order = razorpay_client.order.create(data=data)
            
            # Create local payment record
            payment = Payment(
                payer_id=payer_id,
                payee_id=payee_id,
                group_id=group_id,
                amount=amount,
                razorpay_order_id=razorpay_order['id'],
                status='PENDING'
            )
            db.session.add(payment)
            db.session.commit()
            
            return payment, razorpay_order
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def verify_payment(payment_id, razorpay_payment_id, razorpay_signature):
        """
        Verifies the Razorpay signature to prevent tampering.
        If valid, marks payment as COMPLETEd and updates balances.
        """
        payment = Payment.query.get(payment_id)
        if not payment:
            return False, "Payment record not found"
            
        params_dict = {
            'razorpay_order_id': payment.razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }

        try:
            razorpay_client.utility.verify_payment_signature(params_dict)
            
            # Signature matches
            payment.status = 'COMPLETED'
            payment.razorpay_payment_id = razorpay_payment_id
            
            # Update balances (payer paid payee, so their debt decreases)
            # Find the balance where payer owes payee
            balance_record = Balance.query.filter_by(
                user_id_from=payment.payer_id,
                user_id_to=payment.payee_id,
                group_id=payment.group_id
            ).first()
            
            if balance_record:
                if balance_record.amount >= payment.amount:
                    balance_record.amount -= payment.amount
                else:
                    # They overpaid? Handle or just set to 0 and create reverse
                    diff = payment.amount - balance_record.amount
                    db.session.delete(balance_record)
                    reverse_bal = Balance(
                        user_id_from=payment.payee_id,
                        user_id_to=payment.payer_id,
                        group_id=payment.group_id,
                        amount=diff
                    )
                    db.session.add(reverse_bal)
                    
            db.session.commit()
            return True, "Payment verified and settled"
            
        except razorpay.errors.SignatureVerificationError:
            payment.status = 'FAILED'
            db.session.commit()
            return False, "Invalid signature"
        except Exception as e:
            db.session.rollback()
            return False, str(e)
