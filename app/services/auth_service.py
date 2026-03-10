from flask_jwt_extended import create_access_token
from app.models import User
from app.utils.security import generate_password_hash, check_password_hash
from app.extensions import db
import datetime

class AuthService:
    @staticmethod
    def register_user(data):
        email = data.get('email')
        name = data.get('name')
        password = data.get('password')

        if not email or not name or not password:
            return None, "Missing required fields"

        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return None, "User already exists with this email"

        hashed_password = generate_password_hash(password)
        new_user = User(name=name, email=email, password_hash=hashed_password)
        
        db.session.add(new_user)
        try:
            db.session.commit()
            return new_user, "User registered successfully"
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def login_user(data):
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return None, "Missing credentials"

        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash, password):
            return None, "Invalid email or password"

        if user.is_2fa_enabled:
            return {
                "requires_2fa": True,
                "temp_user_id": user.id
            }, "2FA required"

        # Create normal JWT token
        access_token = create_access_token(identity=user.id, expires_delta=datetime.timedelta(days=1))
        
        return {
            "token": access_token,
            "user": {"id": user.id, "name": user.name, "email": user.email}
        }, "Login successful"

    @staticmethod
    def setup_2fa(user_id):
        import pyotp
        import qrcode
        import base64
        import io

        user = db.session.get(User, user_id)
        if not user:
            return None, "User not found"
            
        secret = pyotp.random_base32()
        totp = pyotp.TOTP(secret)
        provision_uri = totp.provisioning_uri(name=user.email, issuer_name="SmartSplit")
        
        # Generation QR code
        qr = qrcode.make(provision_uri)
        buf = io.BytesIO()
        qr.save(buf, format='PNG')
        img_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        
        return {
            "secret": secret,
            "qr_code": f"data:image/png;base64,{img_b64}"
        }, "2FA Setup Initialized"

    @staticmethod
    def enable_2fa(user_id, data):
        import pyotp
        user = db.session.get(User, user_id)
        if not user:
            return None, "User not found"
            
        secret = data.get('secret')
        code = data.get('code')
        
        if not secret or not code:
            return None, "Missing secret or code"
            
        totp = pyotp.TOTP(secret)
        if totp.verify(code):
            user.totp_secret = secret
            user.is_2fa_enabled = True
            db.session.commit()
            return True, "2-Step Verification enabled successfully"
            
        return None, "Invalid verification code"

    @staticmethod
    def disable_2fa(user_id):
        user = db.session.get(User, user_id)
        if not user:
            return None, "User not found"
            
        user.is_2fa_enabled = False
        user.totp_secret = None
        db.session.commit()
        return True, "2-Step Verification disabled"
        
    @staticmethod
    def verify_2fa_login(data):
        import pyotp
        user_id = data.get('temp_user_id')
        code = data.get('code')
        
        if not user_id or not code:
            return None, "Missing verification data"
            
        user = db.session.get(User, user_id)
        if not user or not user.is_2fa_enabled:
            return None, "2FA not configured for this user"
            
        totp = pyotp.TOTP(user.totp_secret)
        if not totp.verify(code):
            return None, "Invalid verification code"
            
        access_token = create_access_token(identity=user.id, expires_delta=datetime.timedelta(days=1))
        return {
            "token": access_token,
            "user": {"id": user.id, "name": user.name, "email": user.email}
        }, "Login successful"
