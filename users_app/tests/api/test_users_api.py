import pytest
import json
import uuid
import os
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
import sys

# Set up environment variables for testing
os.environ['DB_USER'] = 'test_user'
os.environ['DB_PASSWORD'] = 'test_password'
os.environ['DB_HOST'] = 'localhost'
os.environ['DB_PORT'] = '5432'
os.environ['DB_NAME'] = 'test_db'

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

from models.user import User, utc_now_no_microseconds, to_iso_utc, hash_password


class TestUserModel:
    """Tests for User model"""

    def test_user_creation(self):
        """Test creating a user instance"""
        user = User(
            username="testuser",
            email="test@example.com",
            status="POR_VERIFICAR"
        )
        user.set_password("password123")
        
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.status == "POR_VERIFICAR"
        assert user.salt is not None
        assert user.password is not None

    def test_password_verification(self):
        """Test password verification"""
        user = User(username="testuser", email="test@example.com")
        user.set_password("mypassword")
        
        assert user.verify_password("mypassword") is True
        assert user.verify_password("wrongpassword") is False

    def test_token_generation(self):
        """Test token generation"""
        user = User(username="testuser", email="test@example.com")
        token = user.generate_token()
        
        assert token is not None
        assert user.token == token
        assert user.expireAt is not None
        assert user.is_token_valid() is True

    def test_token_expiration(self):
        """Test token expiration check"""
        user = User(username="testuser", email="test@example.com")
        user.generate_token()
        user.expireAt = utc_now_no_microseconds() - timedelta(hours=1)
        
        assert user.is_token_valid() is False

    def test_to_dict(self):
        """Test to_dict method"""
        user = User(
            id=uuid.uuid4(),
            username="testuser",
            email="test@example.com",
            fullName="Test User",
            dni="123456",
            phoneNumber="+573001234567",
            status="VERIFICADO"
        )
        user.set_password("password")
        
        user_dict = user.to_dict()
        
        assert user_dict["username"] == "testuser"
        assert user_dict["email"] == "test@example.com"
        assert user_dict["fullName"] == "Test User"
        assert user_dict["dni"] == "123456"
        assert user_dict["phoneNumber"] == "+573001234567"
        assert user_dict["status"] == "VERIFICADO"

    def test_to_created_response(self):
        """Test to_created_response method"""
        user = User(username="testuser", email="test@example.com")
        response = user.to_created_response()
        
        assert "id" in response
        assert "createdAt" in response

    def test_to_auth_response(self):
        """Test to_auth_response method"""
        user = User(username="testuser", email="test@example.com")
        user.generate_token()
        response = user.to_auth_response()
        
        assert response["id"]
        assert response["token"] == user.token
        assert response["expireAt"]


class TestUserAPI:
    """Tests for User API endpoints"""

    @patch('routes.users.Session')
    def test_create_user_success(self, mock_session_class, client):
        """Test successful user creation"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.query().filter().first.return_value = None
        
        user_id = str(uuid.uuid4())
        mock_user = User(id=user_id, username="newuser", email="new@example.com")
        mock_session.add = MagicMock()
        mock_session.commit = MagicMock()
        mock_session.close = MagicMock()
        
        # Mock the user creation
        with patch.object(User, '__init__', lambda x, **kwargs: None):
            user = User()
            user.id = uuid.uuid4()
            user.createdAt = utc_now_no_microseconds()
            
            def to_created_response():
                return {
                    "id": str(user.id),
                    "createdAt": to_iso_utc(user.createdAt)
                }
            user.to_created_response = to_created_response
        
        response = client.post('/users', json={
            "username": "newuser",
            "password": "password123",
            "email": "new@example.com"
        })
        
        assert response.status_code == 201

    @patch('routes.users.Session')
    def test_create_user_missing_fields(self, mock_session_class, client):
        """Test user creation with missing fields"""
        response = client.post('/users', json={
            "username": "newuser"
        })
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_create_user_invalid_email(self, mock_session_class, client):
        """Test user creation with invalid email"""
        response = client.post('/users', json={
            "username": "newuser",
            "password": "password123",
            "email": "invalid-email"
        })
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_create_user_invalid_username(self, mock_session_class, client):
        """Test user creation with invalid username"""
        response = client.post('/users', json={
            "username": "new user",
            "password": "password123",
            "email": "new@example.com"
        })
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_create_user_short_password(self, mock_session_class, client):
        """Test user creation with short password"""
        response = client.post('/users', json={
            "username": "newuser",
            "password": "short",
            "email": "new@example.com"
        })
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_create_user_duplicate_username(self, mock_session_class, client):
        """Test user creation with duplicate username"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        existing_user = User(username="existing", email="other@example.com")
        mock_session.query().filter().first.return_value = existing_user
        
        response = client.post('/users', json={
            "username": "existing",
            "password": "password123",
            "email": "new@example.com"
        })
        
        assert response.status_code == 412

    @patch('routes.users.Session')
    def test_update_user_success(self, mock_session_class, client):
        """Test successful user update"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        user_id = str(uuid.uuid4())
        mock_user = MagicMock(spec=User)
        mock_session.query().filter().first.return_value = mock_user
        
        response = client.patch(f'/users/{user_id}', json={
            "fullName": "Updated Name",
            "status": "VERIFICADO"
        })
        
        assert response.status_code == 200

    @patch('routes.users.Session')
    def test_update_user_not_found(self, mock_session_class, client):
        """Test update non-existent user"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.query().filter().first.return_value = None
        
        user_id = str(uuid.uuid4())
        response = client.patch(f'/users/{user_id}', json={
            "fullName": "Updated Name"
        })
        
        assert response.status_code == 404

    @patch('routes.users.Session')
    def test_update_user_no_fields(self, mock_session_class, client):
        """Test update with no fields"""
        user_id = str(uuid.uuid4())
        response = client.patch(f'/users/{user_id}', json={})
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_authenticate_user_success(self, mock_session_class, client):
        """Test successful authentication"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        mock_user = MagicMock(spec=User)
        mock_user.verify_password.return_value = True
        mock_user.generate_token.return_value = "test_token"
        mock_user.to_auth_response.return_value = {
            "id": str(uuid.uuid4()),
            "token": "test_token",
            "expireAt": to_iso_utc(utc_now_no_microseconds())
        }
        
        mock_session.query().filter().first.return_value = mock_user
        
        response = client.post('/users/auth', json={
            "username": "testuser",
            "password": "password123"
        })
        
        assert response.status_code == 200

    @patch('routes.users.Session')
    def test_authenticate_user_invalid_credentials(self, mock_session_class, client):
        """Test authentication with invalid credentials"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.query().filter().first.return_value = None
        
        response = client.post('/users/auth', json={
            "username": "testuser",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 404

    @patch('routes.users.Session')
    def test_authenticate_user_missing_fields(self, mock_session_class, client):
        """Test authentication with missing fields"""
        response = client.post('/users/auth', json={
            "username": "testuser"
        })
        
        assert response.status_code == 400

    @patch('routes.users.Session')
    def test_get_current_user_success(self, mock_session_class, client):
        """Test successful get current user"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        mock_user = MagicMock(spec=User)
        mock_user.is_token_valid.return_value = True
        mock_user.to_dict.return_value = {
            "id": str(uuid.uuid4()),
            "username": "testuser",
            "email": "test@example.com",
            "fullName": "Test User",
            "dni": "123456",
            "phoneNumber": "+573001234567",
            "status": "VERIFICADO"
        }
        
        mock_session.query().filter().first.return_value = mock_user
        
        response = client.get('/users/me', headers={
            "Authorization": "Bearer test_token"
        })
        
        assert response.status_code == 200

    @patch('routes.users.Session')
    def test_get_current_user_no_auth_header(self, mock_session_class, client):
        """Test get current user without auth header"""
        response = client.get('/users/me')
        
        assert response.status_code == 403

    @patch('routes.users.Session')
    def test_get_current_user_invalid_token(self, mock_session_class, client):
        """Test get current user with invalid token"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.query().filter().first.return_value = None
        
        response = client.get('/users/me', headers={
            "Authorization": "Bearer invalid_token"
        })
        
        assert response.status_code == 401

    @patch('routes.users.Session')
    def test_get_current_user_expired_token(self, mock_session_class, client):
        """Test get current user with expired token"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        mock_user = MagicMock(spec=User)
        mock_user.is_token_valid.return_value = False
        
        mock_session.query().filter().first.return_value = mock_user
        
        response = client.get('/users/me', headers={
            "Authorization": "Bearer expired_token"
        })
        
        assert response.status_code == 401

    @patch('routes.users.Session')
    def test_count_users(self, mock_session_class, client):
        """Test count users endpoint"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        mock_session.query().count.return_value = 5
        
        response = client.get('/users/count')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["count"] == 5

    def test_ping(self, client):
        """Test ping endpoint"""
        response = client.get('/users/ping')
        
        assert response.status_code == 200
        assert response.data == b'pong'

    @patch('routes.users.Session')
    def test_reset_database(self, mock_session_class, client):
        """Test reset database endpoint"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        response = client.post('/users/reset')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["msg"] == "Todos los datos fueron eliminados"

    @patch('routes.users.Session')
    def test_get_current_user_invalid_header_format(self, mock_session_class, client):
        """Test get current user with invalid auth header format"""
        response = client.get('/users/me', headers={
            "Authorization": "InvalidFormat"
        })
        
        assert response.status_code == 403

    def test_utc_now_no_microseconds(self):
        """Test utc_now_no_microseconds function"""
        now = utc_now_no_microseconds()
        assert now.microsecond == 0
        assert now.tzinfo == timezone.utc

    def test_to_iso_utc(self):
        """Test to_iso_utc function"""
        now = datetime(2025, 2, 7, 10, 30, 45, tzinfo=timezone.utc)
        iso_string = to_iso_utc(now)
        assert iso_string == "2025-02-07T10:30:45"

    def test_hash_password(self):
        """Test hash_password function"""
        password = "testpassword"
        salt = "testsalt"
        hashed = hash_password(password, salt)
        
        # Same password and salt should produce same hash
        assert hashed == hash_password(password, salt)
        
        # Different salt should produce different hash
        assert hashed != hash_password(password, "differentsalt")
