from datetime import datetime
from app.extensions import db

class Friend(db.Model):
    __tablename__ = 'friends'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id1 = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    user_id2 = db.Column(db.String(36), db.ForeignKey('users.id'), index=True, nullable=False)
    status = db.Column(db.String(20), default='pending') # 'pending', 'accepted'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user1 = db.relationship('User', foreign_keys=[user_id1], backref='friendships_initiated')
    user2 = db.relationship('User', foreign_keys=[user_id2], backref='friendships_received')

    def __repr__(self):
        return f"<Friend {self.user_id1} - {self.user_id2} ({self.status})>"
