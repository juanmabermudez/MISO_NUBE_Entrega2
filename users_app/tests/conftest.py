import pytest
import os
from datetime import datetime, timezone
import sys

# Set up environment variables for testing
os.environ['DB_USER'] = 'test_user'
os.environ['DB_PASSWORD'] = 'test_password'
os.environ['DB_HOST'] = 'localhost'
os.environ['DB_PORT'] = '5432'
os.environ['DB_NAME'] = 'test_db'

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))


@pytest.fixture
def app():
    """Create and configure a test Flask app"""
    os.environ['TESTING'] = 'True'
    
    # Import after setting environment
    from main import app as flask_app
    
    flask_app.config['TESTING'] = True
    
    with flask_app.app_context():
        yield flask_app


@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()


@pytest.fixture
def mock_session(mocker):
    """Mock the database session"""
    return mocker.MagicMock()


@pytest.fixture(autouse=True)
def mock_db_session(mocker):
    """Mock database session for all tests"""
    mock_session_class = mocker.patch('routes.users.Session')
    mock_instance = mocker.MagicMock()
    mock_session_class.return_value = mock_instance
    return mock_instance
