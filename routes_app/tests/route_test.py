import unittest
from datetime import date

from src.app import create_app
from src.models.models import db, Route


class TestRouteView(unittest.TestCase):

    def setUp(self):
        """
        Se ejecuta antes de cada test.
        Crea la app con SQLite en memoria y prepara el cliente HTTP.
        """
        self.app = create_app("sqlite:///:memory:")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        """
        Se ejecuta después de cada test.
        Limpia completamente la base de datos.
        """
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _create_route(self):
        """
        Helper para crear un Route válido en la DB.
        """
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

    def test_get_route_by_id_success(self):
        """
        GET /routes/<id> debe retornar 200 cuando la ruta existe.
        """
        with self.app.app_context():
            route = self._create_route()
            route_id = route.id

        response = self.client.get(f"/routes/{route_id}")

        self.assertEqual(response.status_code, 200)

        data = response.get_json()
        self.assertIsNotNone(data)

        self.assertEqual(data["flightId"], "FL123")
        self.assertEqual(data["sourceAirportCode"], "BOG")
        self.assertEqual(data["destinyAirportCode"], "MDE")

    def test_get_route_by_id_not_found(self):
        """
        GET /routes/<id> debe retornar 404 cuando la ruta no existe.
        """
        response = self.client.get("/routes/12345678-1234-5678-1234-567812345678")
        self.assertEqual(response.status_code, 404)
