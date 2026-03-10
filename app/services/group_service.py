from app.models import Group, GroupMember, User
from app.extensions import db

class GroupService:
    @staticmethod
    def create_group(name, description, creator_id):
        new_group = Group(name=name, description=description, created_by=creator_id)
        db.session.add(new_group)
        db.session.flush() # Get ID
        
        # Add creator as a member
        member = GroupMember(group_id=new_group.id, user_id=creator_id)
        db.session.add(member)
        
        try:
            db.session.commit()
            return new_group, "Group created successfully"
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def add_member(group_id, user_id):
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            return None, "User not found"

        existing_member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
        if existing_member:
            return None, "User is already a member of this group"
            
        new_member = GroupMember(group_id=group_id, user_id=user_id)
        db.session.add(new_member)
        try:
            db.session.commit()
            return new_member, "Member added successfully"
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_user_groups(user_id):
        memberships = GroupMember.query.filter_by(user_id=user_id).all()
        return [m.group for m in memberships]

    @staticmethod
    def get_group_details(group_id):
        return Group.query.get(group_id)
