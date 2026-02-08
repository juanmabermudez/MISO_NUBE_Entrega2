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
        return '', 400
    
    username = data.get('username', '').strip() if isinstance(data.get('username'), str) else data.get('username')
    password = data.get('password', '').strip() if isinstance(data.get('password'), str) else data.get('password')
    email = data.get('email', '').strip() if isinstance(data.get('email'), str) else data.get('email')
    dni = data.get('dni')
    fullName = data.get('fullName')
    phoneNumber = data.get('phoneNumber')
    
    # Validate fields are not empty/None
    if not username or not password or not email:
        return '', 400
    
    if not is_valid_username(username):
        return '', 400
    
    if not is_valid_email(email):
        return '', 400
    
    if len(password) < 6:
        return '', 400
    
    session = Session()
    try:
        # Check if user already exists
        existing_user = session.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        
        if existing_user:
            session.close()
            return '', 412
        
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
        return '', 412
    except Exception as e:
        session.rollback()
        session.close()
        return '', 400


@users_blueprint.route('/users/<user_id>', methods=['PATCH'])
def update_user(user_id):
    """Update user information"""
    data = request.get_json()
    
    # Validate that body is not empty
    if not data or len(data) == 0:
        return '', 400
    
    # Validate that only allowed fields are present
    allowed_fields = {'status', 'dni', 'fullName', 'phoneNumber'}
    provided_fields = set(data.keys())
    
    # Check if at least one allowed field is present
    if not provided_fields.intersection(allowed_fields):
        return '', 400
    
    # Check if any disallowed fields are present
    if not provided_fields.issubset(allowed_fields):
        return '', 400
    
    session = Session()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        
        if not user:
            session.close()
            return '', 404
        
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
        return '', 400


@users_blueprint.route('/users/auth', methods=['POST'])
def authenticate_user():
    """Generate token for user"""
    data = request.get_json()
    
    # Validate required fields
    if not data or 'username' not in data or 'password' not in data:
        return '', 400
    
    username = data.get('username', '').strip() if isinstance(data.get('username'), str) else data.get('username')
    password = data.get('password', '').strip() if isinstance(data.get('password'), str) else data.get('password')
    
    if not username or not password:
        return '', 400
    
    session = Session()
    try:
        user = session.query(User).filter(User.username == username).first()
        
        if not user or not user.verify_password(password):
            session.close()
            return '', 404
        
        user.generate_token()
        session.commit()
        
        response = user.to_auth_response()
        session.close()
        return jsonify(response), 200
        
    except Exception as e:
        session.rollback()
        session.close()
        return '', 400


@users_blueprint.route('/users/me', methods=['GET'])
def get_current_user():
    """Get current user information"""
    auth_header = request.headers.get('Authorization')
    
    if not auth_header:
        return '', 403
    
    # Parse Bearer token
    try:
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return '', 403
        token = parts[1]
    except:
        return '', 403
    
    session = Session()
    try:
        user = session.query(User).filter(User.token == token).first()
        
        if not user or not user.is_token_valid():
            session.close()
            return '', 401
        
        response = user.to_dict()
        session.close()
        return jsonify(response), 200
        
    except Exception as e:
        session.rollback()
        session.close()
        return '', 401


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
