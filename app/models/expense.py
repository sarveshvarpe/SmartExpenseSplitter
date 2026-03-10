from datetime import datetime
from app.extensions import db

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    expenses = db.relationship('Expense', back_populates='category')

    def __repr__(self):
        return f"<Category {self.name}>"


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=True, index=True)
    payer_id = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), default='INR')
    date = db.Column(db.DateTime, default=datetime.utcnow)
    receipt_img_url = db.Column(db.String(255), nullable=True)
    split_type = db.Column(db.String(20), default='EQUAL') # 'EQUAL', 'EXACT', 'PERCENTAGE', 'SHARES'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group = db.relationship('Group', back_populates='expenses')
    payer = db.relationship('User', foreign_keys=[payer_id])
    category = db.relationship('Category', back_populates='expenses')
    splits = db.relationship('ExpenseSplit', back_populates='expense', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Expense {self.description} - {self.amount}>"
