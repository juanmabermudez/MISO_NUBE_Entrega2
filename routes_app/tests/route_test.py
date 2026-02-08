import unittest
import os
from datetime import date
from unittest.mock import patch, MagicMock

from src.app import create_app
from src.models.models import db, Route


class TestRouteView(unittest.TestCase):

    def setUp(self):
        os.environ["USERS_PATH"] = "http://mock-users"

        self.app = create_app("sqlite:///:memory:")
        self.client = self.app.test_client()

        self.headers = {
            "Authorization": "Bearer test-token"
        }

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _create_route(self):
        route = Route(
            flightId="FL123",
            sourceAirportCode="BOG",
            sourceCountry="CO",
            destinyAirportCode="MDE",
            destinyCountry="CO",
            bagCost=25.5,
            plannedStartDate=date(2024, 1, 10),
            plannedEndDate=date(2024, 1, 20),
            createdAt=date(2024, 1, 1),
            updatedAt=None
        )
        db.session.add(route)
        db.session.commit()
        return route

    @patch("src.views.route.requests.get")
    def test_get_route_by_id_success(self, mock_get):
        # 🔧 Simular token válido
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        with self.app.app_context():
            route = self._create_route()
            route_id = route.id

        response = self.client.get(
            f"/routes/{route_id}",
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        data = response.get_json()

        self.assertEqual(data["flightId"], "FL123")
        self.assertEqual(data["sourceAirportCode"], "BOG")
        self.assertEqual(data["destinyAirportCode"], "MDE")

    @patch("src.views.route.requests.get")
    def test_get_route_by_id_not_found(self, mock_get):
        # 🔧 Simular token válido
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        fake_uuid = "12345678-1234-5678-1234-567812345678"

        response = self.client.get(
            f"/routes/{fake_uuid}",
            headers=self.headers
        )

        self.assertEqual(response.status_code, 404)
