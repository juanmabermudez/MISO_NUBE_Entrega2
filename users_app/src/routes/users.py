from flask import Blueprint, request, jsonify
from errors.errors import HttpError
from models.user import User, utc_now_no_microseconds
from session import Session
from sqlalchemy.exc import IntegrityError
import re

users_blueprint = Blueprint('users', __name__)


def is_valid_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def is_valid_username(username: str) -> bool:
    """Validate username - no spaces or special characters"""
    pattern = r'^[a-zA-Z0-9_-]+$'
    return re.match(pattern, username) is not None


@users_blueprint.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    data = request.get_json()
    
    # Validate required fields
    if not data or not all(key in data for key in ['username', 'password', 'email']):
        raise HttpError("Missing required fields: username, password, email", 400)
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    email = data.get('email', '').strip()
    dni = data.get('dni')
    fullName = data.get('fullName')
    phoneNumber = data.get('phoneNumber')
    
    # Validate fields
    if not username or not password or not email:
        raise HttpError("username, password, and email cannot be empty", 400)
    
    if not is_valid_username(username):
        raise HttpError("username can only contain letters, numbers, hyphens, and underscores", 400)
    
    if not is_valid_email(email):
        raise HttpError("email format is invalid", 400)
    
    if len(password) < 6:
        raise HttpError("password must be at least 6 characters long", 400)
    
    session = Session()
    try:
        # Check if user already exists
        existing_user = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            raise HttpError("User with this username or email already exists", 412)
        
        # Create new user
        user = User(
            username=username,
            email=email,
            dni=dni,
            fullName=fullName,
            phoneNumber=phoneNumber,
            status="POR_VERIFICAR"
        )
        user.set_password(password)
        
        session.add(user)
        session.commit()
        
        response = user.to_created_response()
        session.close()
        return jsonify(response), 201
        
    except IntegrityError:
        session.rollback()
        session.close()
        raise HttpError("User with this username or email already exists", 412)
    except Exception as e:
        session.rollback()
        session.close()
        raise HttpError(str(e), 400)


@users_blueprint.route('/users/<user_id>', methods=['PATCH'])
def update_user(user_id):
    """Update user information"""
    data = request.get_json()
    
    if not data or len(data) == 0:
        raise HttpError("Request body must contain at least one field to update", 400)
    
    # Validate that only allowed fields are present
    allowed_fields = {'status', 'dni', 'fullName', 'phoneNumber'}
    provided_fields = set(data.keys())
    
    if not provided_fields.issubset(allowed_fields):
        raise HttpError(f"Only these fields can be updated: {', '.join(allowed_fields)}", 400)
    
    session = Session()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        
        if not user:
            session.close()
            raise HttpError("User not found", 404)
        
        # Update only provided fields
        if 'status' in data:
            user.status = data['status']
        if 'dni' in data:
            user.dni = data['dni']
        if 'fullName' in data:
            user.fullName = data['fullName']
        if 'phoneNumber' in data:
            user.phoneNumber = data['phoneNumber']
        
        user.updatedAt = utc_now_no_microseconds()
        session.commit()
        
        response = {"msg": "el usuario ha sido actualizado"}
        session.close()
        return jsonify(response), 200
        
    except Exception as e:
        session.rollback()
        session.close()
        raise HttpError(str(e), 400)


@users_blueprint.route('/users/auth', methods=['POST'])
def authenticate_user():
    """Generate token for user"""
    data = request.get_json()
    
    if not data or 'username' not in data or 'password' not in data:
        raise HttpError("Missing required fields: username, password", 400)
    
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        raise HttpError("username and password cannot be empty", 400)
    
    session = Session()
    try:
        user = session.query(User).filter(User.username == username).first()
        
        if not user or not user.verify_password(password):
            session.close()
            raise HttpError("User not found or invalid password", 404)
        
        user.generate_token()
        session.commit()
        
        response = user.to_auth_response()
        session.close()
        return jsonify(response), 200
        
    except Exception as e:
        session.rollback()
        session.close()
        raise HttpError(str(e), 400)


@users_blueprint.route('/users/me', methods=['GET'])
def get_current_user():
    """Get current user information"""
    auth_header = request.headers.get('Authorization')
    
    if not auth_header:
        raise HttpError("Authorization header is required", 403)
    
    # Parse Bearer token
    try:
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            raise HttpError("Invalid authorization header format", 403)
        token = parts[1]
    except:
        raise HttpError("Invalid authorization header format", 403)
    
    session = Session()
    try:
        user = session.query(User).filter(User.token == token).first()
        
        if not user or not user.is_token_valid():
            session.close()
            raise HttpError("Invalid or expired token", 401)
        
        response = user.to_dict()
        session.close()
        return jsonify(response), 200
        
    except HttpError:
        session.close()
        raise
    except Exception as e:
        session.rollback()
        session.close()
        raise HttpError(str(e), 401)


@users_blueprint.route('/users/count', methods=['GET'])
def count_users():
    """Get count of all users"""
    session = Session()
    try:
        count = session.query(User).count()
        session.close()
        return jsonify({"count": count}), 200
    except Exception as e:
        session.close()
        raise HttpError(str(e), 400)


@users_blueprint.route('/users/ping', methods=['GET'])
def ping():
    """Health check endpoint"""
    return 'pong'


@users_blueprint.route('/users/reset', methods=['POST'])
def reset_database():
    """Delete all users from database"""
    session = Session()
    try:
        session.query(User).delete()
        session.commit()
        session.close()
        return jsonify({"msg": "Todos los datos fueron eliminados"}), 200
    except Exception as e:
        session.rollback()
        session.close()
        raise HttpError(str(e), 400)
