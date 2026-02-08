import unittest
from unittest.mock import patch, MagicMock
from src.app import create_app
from src.models.models import db, Route
import os


class TestRouteView(unittest.TestCase):

    def setUp(self):
        # Crear app usando factory (OBLIGATORIO)
        self.app = create_app("sqlite:///:memory:")
        self.ctx = self.app.app_context()
        self.ctx.push()

        db.create_all()
        self.client = self.app.test_client()

        os.environ["USERS_PATH"] = "http://mock-users"

        self.valid_headers = {
            "Authorization": "valid-token"
        }

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    # ---------- GET /routes/<id> ----------

    def test_get_invalid_uuid(self):
        response = self.client.get(
            "/routes/invalid-uuid",
            headers=self.valid_headers
        )
        self.assertEqual(response.status_code, 400)

    def test_get_no_token(self):
        response = self.client.get("/routes/123")
        self.assertEqual(response.status_code, 403)

    @patch("requests.get")
    def test_get_invalid_token(self, mock_get):
        mock_get.return_value.status_code = 401

        response = self.client.get(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )
        self.assertEqual(response.status_code, 401)

    @patch("requests.get")
    @patch.object(Route, "query")
    def test_get_route_not_found(self, mock_query, mock_get):
        mock_get.return_value.status_code = 200
        mock_query.filter_by.return_value.first.return_value = None

        response = self.client.get(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )

        self.assertEqual(response.status_code, 404)

    @patch("requests.get")
    @patch.object(Route, "query")
    def test_get_route_success(self, mock_query, mock_get):
        mock_get.return_value.status_code = 200

        mock_route = MagicMock()
        mock_route.id = "12345678-1234-5678-1234-567812345678"
        mock_query.filter_by.return_value.first.return_value = mock_route

        response = self.client.get(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )

        self.assertEqual(response.status_code, 200)

    # ---------- DELETE /routes/<id> ----------

    def test_delete_no_token(self):
        response = self.client.delete(
            "/routes/12345678-1234-5678-1234-567812345678"
        )
        self.assertEqual(response.status_code, 403)

    @patch("requests.get")
    def test_delete_invalid_token(self, mock_get):
        mock_get.return_value.status_code = 401

        response = self.client.delete(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )

        self.assertEqual(response.status_code, 401)

    def test_delete_invalid_uuid(self):
        response = self.client.delete(
            "/routes/invalid-uuid",
            headers=self.valid_headers
        )
        self.assertEqual(response.status_code, 400)

    @patch("requests.get")
    @patch.object(Route, "query")
    def test_delete_route_not_found(self, mock_query, mock_get):
        mock_get.return_value.status_code = 200
        mock_query.filter_by.return_value.first.return_value = None

        response = self.client.delete(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )

        self.assertEqual(response.status_code, 404)

    @patch("requests.get")
    @patch.object(Route, "query")
    @patch.object(db.session, "delete")
    def test_delete_route_success(self, mock_delete, mock_query, mock_get):
        mock_get.return_value.status_code = 200

        mock_route = MagicMock()
        mock_route.id = "12345678-1234-5678-1234-567812345678"
        mock_query.filter_by.return_value.first.return_value = mock_route

        response = self.client.delete(
            "/routes/12345678-1234-5678-1234-567812345678",
            headers=self.valid_headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["msg"], "el trayecto fue eliminado")
