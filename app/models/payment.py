from datetime import datetime
from app.extensions import db

class Payment(db.Model):
    __tablename__ = 'payments'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    payer_id = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    payee_id = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=True, index=True)
    
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='PENDING') # 'PENDING', 'COMPLETED', 'FAILED'
    
    razorpay_order_id = db.Column(db.String(100), nullable=True)
    razorpay_payment_id = db.Column(db.String(100), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    payer = db.relationship('User', foreign_keys=[payer_id])
    payee = db.relationship('User', foreign_keys=[payee_id])
    group = db.relationship('Group')

    def __repr__(self):
        return f"<Payment {self.amount} from {self.payer_id} to {self.payee_id} ({self.status})>"
