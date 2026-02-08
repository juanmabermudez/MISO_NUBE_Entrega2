import pytest
import os
from datetime import datetime, timezone
import sys
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

# Set up environment variables for testing
os.environ['DB_USER'] = 'test_user'
os.environ['DB_PASSWORD'] = 'test_password'
os.environ['DB_HOST'] = 'localhost'
os.environ['DB_PORT'] = '5432'
os.environ['DB_NAME'] = 'test_db'
os.environ['TESTING'] = 'True'

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Create in-memory SQLite database for testing with foreign keys enabled
test_engine = create_engine('sqlite:///:memory:', echo=False)

# Enable foreign keys in SQLite
@event.listens_for(test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

test_session_factory = sessionmaker(bind=test_engine)


@pytest.fixture(scope="function")
def app():
    """Create and configure a test Flask app"""
    # Mock session before importing main
    import session as session_module
    session_module.engine = test_engine
    session_module.Session = test_session_factory
    
    # Import after mocking
    from main import app as flask_app
    
    # Create tables in test database
    from models.user import Base
    Base.metadata.create_all(test_engine)
    
    flask_app.config['TESTING'] = True
    
    with flask_app.app_context():
        yield flask_app
    
    # Clean up after test
    Base.metadata.drop_all(test_engine)


@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()
