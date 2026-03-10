from datetime import datetime
from app.extensions import db

class Balance(db.Model):
    """
    Materialized view/table tracking who owes whom.
    Amount is positive if user_id_from owes user_id_to.
    """
    __tablename__ = 'balances'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id_from = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    user_id_to = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=True, index=True)
    
    amount = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user_from = db.relationship('User', foreign_keys=[user_id_from])
    user_to = db.relationship('User', foreign_keys=[user_id_to])
    group = db.relationship('Group')

    __table_args__ = (
        db.UniqueConstraint('user_id_from', 'user_id_to', 'group_id', name='uq_balance_from_to_group'),
    )

    def __repr__(self):
        return f"<Balance {self.user_id_from} owes {self.user_id_to}: {self.amount}>"
