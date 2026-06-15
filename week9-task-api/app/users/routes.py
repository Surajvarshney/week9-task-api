from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, db
from app.utils.responses import success_response, error_response, paginated_response
from app.utils.validators import validate_email, validate_username
from app import limiter

users_bp = Blueprint('users', __name__)

@users_bp.route('/', methods=['GET'])
@jwt_required()
def get_users():
    """Get all users with pagination"""
    current_user_id = get_jwt_identity()
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Limit per_page
    if per_page > 100:
        per_page = 100
    
    # Search filter
    search = request.args.get('search', '')
    
    query = User.query
    if search:
        query = query.filter(
            (User.username.contains(search)) | 
            (User.email.contains(search))
        )
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    users_data = [user.to_dict() for user in pagination.items]
    
    return paginated_response(
        users_data, 
        page, 
        per_page, 
        pagination.total, 
        'users.get_users'
    )

@users_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Get a specific user by ID"""
    current_user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    if not user:
        return error_response("User not found", 404)
    
    return success_response(user.to_dict(), "User found")

@users_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """Update a user"""
    current_user_id = get_jwt_identity()
    
    # Only allow users to update themselves
    if current_user_id != user_id:
        return error_response("You can only update your own profile", 403)
    
    user = User.query.get(user_id)
    if not user:
        return error_response("User not found", 404)
    
    data = request.get_json()
    
    # Update username
    if 'username' in data:
        valid, msg = validate_username(data['username'])
        if not valid:
            return error_response(msg, 400)
        
        # Check if username taken
        existing = User.query.filter_by(username=data['username']).first()
        if existing and existing.id != user_id:
            return error_response("Username already taken", 409)
        
        user.username = data['username']
    
    # Update email
    if 'email' in data:
        if not validate_email(data['email']):
            return error_response("Invalid email format", 400)
        
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            return error_response("Email already registered", 409)
        
        user.email = data['email']
    
    db.session.commit()
    
    return success_response(user.to_dict(), "User updated successfully")

@users_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """Delete a user"""
    current_user_id = get_jwt_identity()
    
    # Only allow users to delete themselves
    if current_user_id != user_id:
        return error_response("You can only delete your own account", 403)
    
    user = User.query.get(user_id)
    if not user:
        return error_response("User not found", 404)
    
    db.session.delete(user)
    db.session.commit()
    
    return success_response(None, "User deleted successfully", 200)