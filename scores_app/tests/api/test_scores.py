import json
import pytest
from uuid import uuid4


class TestCreateScore:
    """Tests for POST /scores/ endpoint."""

    def test_create_score_success(self, client):
        """Test creating a score successfully."""
        offer_id = str(uuid4())
        payload = {
            "offer_id": offer_id,
            "offer_value": 50.0,
            "size": "MEDIUM",
            "fragile": False
        }

        response = client.post('/scores/', 
                               data=json.dumps(payload),
                               content_type='application/json')

        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'data' in data
        assert data['data']['offer_id'] == offer_id
        assert data['data']['score'] > 0
        assert 'Score created successfully' in data['msg']

    def test_create_score_missing_offer_id(self, client):
        """Test creating a score without offer_id."""
        payload = {
            "offer_value": 50.0,
            "size": "MEDIUM",
            "fragile": False
        }

        response = client.post('/scores/', 
                               data=json.dumps(payload),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'offer_id is required' in data['msg']

    def test_create_score_missing_offer_value(self, client):
        """Test creating a score without offer_value."""
        payload = {
            "offer_id": str(uuid4()),
            "size": "MEDIUM",
            "fragile": False
        }

        response = client.post('/scores/', 
                               data=json.dumps(payload),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'offer_value is required' in data['msg']

    def test_create_score_missing_size(self, client):
        """Test creating a score without size."""
        payload = {
            "offer_id": str(uuid4()),
            "offer_value": 50.0,
            "fragile": False
        }

        response = client.post('/scores/', 
                               data=json.dumps(payload),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'size is required' in data['msg']


class TestGetScore:
    """Tests for GET /scores/offer/{offer_id} endpoint."""

    def test_get_score_value_not_found(self, client):
        """Test getting score value for non-existent offer."""
        offer_id = str(uuid4())
        response = client.get(f'/scores/offer/{offer_id}/value')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['data']['score'] is None


class TestHealth:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
