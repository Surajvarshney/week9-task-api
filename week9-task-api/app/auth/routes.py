from flask import Blueprint, request
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app.models import User, db
from app.utils.responses import success_response, error_response
from app.utils.validators import validate_email, validate_password, validate_username
from app.utils.decorators import validate_json
from app import limiter

auth_bp = Blueprint('auth', __name__)

def validate_register_data(data):
    """Validate registration data"""
    if not data.get('username'):
        return False, "Username is required"
    if not data.get('email'):
        return False, "Email is required"
    if not data.get('password'):
        return False, "Password is required"
    
    valid, msg = validate_username(data['username'])
    if not valid:
        return False, msg
    
    if not validate_email(data['email']):
        return False, "Invalid email format"
    
    valid, msg = validate_password(data['password'])
    if not valid:
        return False, msg
    
    return True, "Valid"

def validate_login_data(data):
    """Validate login data"""
    if not data.get('email'):
        return False, "Email is required"
    if not data.get('password'):
        return False, "Password is required"
    return True, "Valid"

@auth_bp.route('/register', methods=['POST'])
@limiter.limit("5/minute")
@validate_json(validate_register_data)
def register():
    """Register a new user"""
    data = request.get_json()
    
    # Check if user exists
    if User.query.filter_by(email=data['email']).first():
        return error_response("Email already registered", 409)
    
    if User.query.filter_by(username=data['username']).first():
        return error_response("Username already taken", 409)
    
    # Create user
    user = User(
        username=data['username'],
        email=data['email']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    # Create access token
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    
    return success_response({
        'user': user.to_dict(),
        'access_token': access_token,
        'refresh_token': refresh_token
    }, "User registered successfully", 201)

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("10/minute")
@validate_json(validate_login_data)
def login():
    """Login user"""
    data = request.get_json()
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return error_response("Invalid email or password", 401)
    
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    
    return success_response({
        'user': user.to_dict(),
        'access_token': access_token,
        'refresh_token': refresh_token
    }, "Login successful")

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    user_id = get_jwt_identity()
    new_access_token = create_access_token(identity=user_id)
    
    return success_response({
        'access_token': new_access_token
    }, "Token refreshed successfully")

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user info"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return error_response("User not found", 404)
    
    return success_response(user.to_dict(), "User found")