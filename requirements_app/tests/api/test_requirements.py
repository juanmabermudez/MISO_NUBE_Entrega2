import pytest
import json


@pytest.fixture
def client():
    """Flask test client."""
    from src.main import app
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestRF003CreatePublication:
    """Tests for RF-003: Create Publication."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'

    def test_create_publication_missing_auth(self, client):
        """Test creating publication without auth header."""
        response = client.post('/rf003/posts',
                              json={},
                              content_type='application/json')
        assert response.status_code == 401

    def test_rf004_missing_post_id(self, client):
        """Test RF-004 with missing post_id."""
        response = client.post('/rf004/posts//offers',
                              headers={'Authorization': 'Bearer test-user'},
                              json={},
                              content_type='application/json')
        # Should fail or redirect due to empty post_id
        assert response.status_code in [404, 400, 405]

    def test_rf005_missing_auth(self, client):
        """Test RF-005 without auth header."""
        response = client.get('/rf005/posts/test-post-id')
        assert response.status_code == 401
