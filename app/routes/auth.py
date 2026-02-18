from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import os

from app.models.user import User
from app.utils.validators import validate_login_data, validate_registration_data

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()
    
    # Validate input
    errors = validate_login_data(data)
    if errors:
        return jsonify({
            'success': False,
            'message': 'Validation failed',
            'errors': errors
        }), 400
    
    # Find user
    user = User.find_by_username(data['username'])
    
    if not user:
        return jsonify({
            'success': False,
            'message': 'Invalid credentials'
        }), 401
    
    # Check if user is active
    if not user.get('isActive', True):
        return jsonify({
            'success': False,
            'message': 'Account is deactivated'
        }), 401
    
    # Verify password
    if not User.check_password(data['password'], user['password']):
        return jsonify({
            'success': False,
            'message': 'Invalid credentials'
        }), 401
    
    # Update last login
    User.update_last_login(str(user['_id']))
    
    # Create JWT token
    access_token = create_access_token(identity=str(user['_id']))
    
    return jsonify({
        'success': True,
        'message': 'Login successful',
        'data': {
            'token': access_token,
            'user': User.to_json(user)
        }
    })

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user (admin only - when enabled)"""
    # Check if registration is allowed
    allow_registration = os.getenv('ALLOW_REGISTRATION', 'false').lower() == 'true'
    admin_secret = os.getenv('ADMIN_SECRET_KEY', '')
    
    data = request.get_json()
    
    # Check secret key if registration is disabled
    if not allow_registration:
        provided_secret = data.get('secretKey', '')
        if provided_secret != admin_secret:
            return jsonify({
                'success': False,
                'message': 'Registration is disabled'
            }), 403
    
    # Validate input
    errors = validate_registration_data(data)
    if errors:
        return jsonify({
            'success': False,
            'message': 'Validation failed',
            'errors': errors
        }), 400
    
    # Check if user already exists
    if User.exists(username=data['username'], email=data['email']):
        return jsonify({
            'success': False,
            'message': 'User with this email or username already exists'
        }), 400
    
    # Create user
    user_data = {
        'username': data['username'],
        'email': data['email'].lower(),
        'password': data['password'],
        'role': data.get('role', 'admin')
    }
    
    user = User.create(user_data)
    
    # Create JWT token
    access_token = create_access_token(identity=str(user['_id']))
    
    return jsonify({
        'success': True,
        'message': 'User registered successfully',
        'data': {
            'token': access_token,
            'user': User.to_json(user)
        }
    }), 201

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    """Get current user info"""
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    
    if not user:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': User.to_json(user)
    })

@auth_bp.route('/password', methods=['PUT'])
@jwt_required()
def change_password():
    """Change user password"""
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if 'currentPassword' not in data or 'newPassword' not in data:
        return jsonify({
            'success': False,
            'message': 'Current password and new password are required'
        }), 400
    
    # Get user with password
    user = User.find_by_id(user_id)
    if not user:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404
    
    # Verify current password
    if not User.check_password(data['currentPassword'], user['password']):
        return jsonify({
            'success': False,
            'message': 'Current password is incorrect'
        }), 400
    
    # Update password
    from app.utils.db import get_db
    get_db().users.update_one(
        {'_id': user['_id']},
        {'$set': {'password': User.hash_password(data['newPassword'])}}
    )
    
    return jsonify({
        'success': True,
        'message': 'Password changed successfully'
    })
