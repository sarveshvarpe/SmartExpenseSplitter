from flask import Blueprint, render_template

view_bp = Blueprint('views', __name__)

@view_bp.route('/')
def home():
    return render_template('dashboard.html')

@view_bp.route('/login')
def login():
    return render_template('login.html')

@view_bp.route('/signup')
def signup():
    return render_template('signup.html')

@view_bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@view_bp.route('/groups')
def groups():
    return render_template('groups.html')

@view_bp.route('/groups/<int:group_id>')
def group_detail(group_id):
    return render_template('group_detail.html', group_id=group_id)

@view_bp.route('/analytics')
def analytics():
    return render_template('analytics.html')

@view_bp.route('/balances')
def balances():
    return render_template('balances.html')

@view_bp.route('/profile')
def profile():
    return render_template('profile.html')
