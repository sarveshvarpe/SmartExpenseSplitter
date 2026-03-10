from app.models import User, Friend
from app.extensions import db

class UserService:
    @staticmethod
    def get_user_by_id(user_id):
        return User.query.get(user_id)
        
    @staticmethod
    def search_users(query, current_user_id):
        users = User.query.filter(User.email.ilike(f"%{query}%"), User.id != current_user_id).all()
        return users

class FriendService:
    @staticmethod
    def add_friend(user_id1, user_id2):
        if user_id1 == user_id2:
            return None, "Cannot add yourself as a friend"
            
        # Check if friendship already exists
        existing = Friend.query.filter(
            ((Friend.user_id1 == user_id1) & (Friend.user_id2 == user_id2)) |
            ((Friend.user_id1 == user_id2) & (Friend.user_id2 == user_id1))
        ).first()
        
        if existing:
            return None, "Friendship already exists or is pending"
            
        new_friend = Friend(user_id1=user_id1, user_id2=user_id2, status='pending')
        db.session.add(new_friend)
        try:
            db.session.commit()
            return new_friend, "Friend request sent"
        except Exception as e:
            db.session.rollback()
            return None, str(e)
            
    @staticmethod
    def get_friends(user_id):
        friends = Friend.query.filter(
            ((Friend.user_id1 == user_id) | (Friend.user_id2 == user_id)) &
            (Friend.status == 'accepted')
        ).all()
        
        friend_users = []
        for f in friends:
            if f.user_id1 == user_id:
                friend_users.append(f.user2)
            else:
                friend_users.append(f.user1)
                
        return friend_users
