from datetime import datetime
from app.extensions import db

class Receipt(db.Model):
    __tablename__ = 'receipts'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    expense_id = db.Column(db.Integer, db.ForeignKey('expenses.id'), nullable=False, unique=True)
    
    extracted_text = db.Column(db.Text, nullable=True)
    vendor_name = db.Column(db.String(255), nullable=True)
    tax_amount = db.Column(db.Numeric(10, 2), nullable=True)
    tip_amount = db.Column(db.Numeric(10, 2), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship
    expense = db.relationship('Expense', backref=db.backref('receipt_data', uselist=False))

    def __repr__(self):
        return f"<Receipt vendor={self.vendor_name}>"
