from app.extensions import db

class ExpenseSplit(db.Model):
    __tablename__ = 'expense_splits'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    expense_id = db.Column(db.Integer, db.ForeignKey('expenses.id'), index=True, nullable=False)
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    
    amount_owed = db.Column(db.Numeric(10, 2), nullable=False) # The actual calculated amount
    percentage = db.Column(db.Numeric(5, 2), nullable=True)     # If split_type was PERCENTAGE
    shares = db.Column(db.Integer, nullable=True)               # If split_type was SHARES

    # Relationships
    expense = db.relationship('Expense', back_populates='splits')
    user = db.relationship('User', foreign_keys=[user_id])

    __table_args__ = (
        db.UniqueConstraint('expense_id', 'user_id', name='uq_expense_user_split'),
    )

    def __repr__(self):
        return f"<ExpenseSplit user={self.user_id} amt={self.amount_owed}>"
