from app.extensions import bcrypt

def generate_password_hash(password):
    return bcrypt.generate_password_hash(password).decode('utf-8')

def check_password_hash(pw_hash, password):
    return bcrypt.check_password_hash(pw_hash, password)
