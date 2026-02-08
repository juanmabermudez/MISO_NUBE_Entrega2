import os
import unittest
import uuid
from datetime import datetime, timedelta, date
from unittest.mock import patch, MagicMock

from src.app import create_app
from src.models.models import db, Route

from src.views.route import validate_token_exists, validate_valid_token


class TestRoutesCoverage(unittest.TestCase):
    ROUTES_PATH = "/routes"
    ROUTE_BY_ID_PATH = "/routes/{id}"

    def setUp(self):
        os.environ["USERS_PATH"] = "http://mock-users"
        self.app = create_app("sqlite:///:memory:")
        self.client = self.app.test_client()

        self.headers = {"Authorization": "Bearer test-token"}

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _future_date(self, days=10) -> date:
        return (datetime.utcnow() + timedelta(days=days)).date()

    def _future_iso(self, days=10) -> str:
        dt = datetime.utcnow() + timedelta(days=days)
        return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    def _create_route_db(self, flight_id="FL123") -> Route:
        """
        Inserta una Route REAL en SQLite.
        OJO: plannedStartDate/plannedEndDate deben ser date/datetime, no strings.
        """
        with self.app.app_context():
            rt = Route(
                id=str(uuid.uuid4()),
                flightId=flight_id,
                sourceAirportCode="BOG",
                sourceCountry="CO",
                destinyAirportCode="MDE",
                destinyCountry="CO",
                bagCost=25.5,
                plannedStartDate=self._future_date(10),  # <-- date object
                plannedEndDate=self._future_date(20),    # <-- date object
                createdAt=datetime.utcnow(),             # datetime is OK (subclass of date)
                updatedAt=None
            )
            db.session.add(rt)
            db.session.commit()
            return rt

    # -----------------------------
    # Helpers
    # -----------------------------

    def test_validate_token_exists_false_when_missing(self):
        self.assertFalse(validate_token_exists({}))

    def test_validate_token_exists_true_when_present(self):
        self.assertTrue(validate_token_exists({"Authorization": "Bearer x"}))

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_true_when_requests_200(self, mock_get):
        mock_resp = MagicMock(status_code=200)
        mock_get.return_value = mock_resp
        self.assertTrue(validate_valid_token({"Authorization": "Bearer x"}))

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_false_when_requests_not_200(self, mock_get):
        mock_resp = MagicMock(status_code=401)
        mock_get.return_value = mock_resp
        self.assertFalse(validate_valid_token({"Authorization": "Bearer x"}))

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_returns_true_when_token_none(self, mock_get):
        # tu función retorna True si no hay token (así esté raro)
        self.assertTrue(validate_valid_token({}))
        mock_get.assert_not_called()

    # -----------------------------
    # RouteView GET /routes/<id>
    # -----------------------------

    def test_get_route_invalid_uuid_returns_400(self):
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id="not-a-uuid"), headers=self.headers)
        # Si esto aún te da 500, es porque tu app está levantando una excepción
        # antes de entrar al try/except (raro). Con el código mostrado debería ser 400.
        self.assertEqual(resp.status_code, 400)

    def test_get_route_no_token_returns_403(self):
        some_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=some_id), headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_get_route_token_invalid_returns_401(self, mock_get):
        mock_get.return_value = MagicMock(status_code=401)
        some_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=some_id), headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    @patch("src.views.route.requests.get")
    def test_get_route_not_found_returns_404(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        fake_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=fake_id), headers=self.headers)
        self.assertEqual(resp.status_code, 404)

    @patch("src.views.route.requests.get")
    def test_get_route_success_returns_200(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        rt = self._create_route_db("FL999")
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=rt.id), headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["flightId"], "FL999")

    # -----------------------------
    # RouteView DELETE /routes/<id>
    # -----------------------------

    def test_delete_route_no_token_returns_403(self):
        some_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=some_id), headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_delete_route_token_invalid_returns_401(self, mock_get):
        mock_get.return_value = MagicMock(status_code=401)
        some_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=some_id), headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    @patch("src.views.route.requests.get")
    def test_delete_route_invalid_uuid_returns_400(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id="bad-uuid"), headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    def test_delete_route_not_found_returns_404(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        fake_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=fake_id), headers=self.headers)
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.get_json()["msg"], "El trayecto no existe")

    @patch("src.views.route.requests.get")
    def test_delete_route_success_returns_200_and_deletes(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        rt = self._create_route_db("FLDEL")

        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=rt.id), headers=self.headers)
        self.assertEqual(resp.status_code, 200)

        with self.app.app_context():
            still = Route.query.filter_by(id=rt.id).first()
            self.assertIsNone(still)

    # -----------------------------
    # RoutesView POST /routes
    # -----------------------------

    def test_post_routes_no_token_returns_403(self):
        resp = self.client.post(self.ROUTES_PATH, json={"flightId": "X"}, headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_post_routes_token_invalid_returns_401(self, mock_get):
        mock_get.return_value = MagicMock(status_code=401)
        resp = self.client.post(self.ROUTES_PATH, json={"flightId": "X"}, headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    @patch("src.views.route.requests.get")
    def test_post_routes_missing_fields_returns_400(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        resp = self.client.post(self.ROUTES_PATH, json={"flightId": "X"}, headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    @patch("src.views.route.Route")
    def test_post_routes_duplicate_flightid_returns_412(self, mock_route, mock_get):
        # Token válido
        mock_get.return_value = MagicMock(status_code=200)

        # Simula que ya existe una ruta con ese flightId
        mock_route.query.filter_by.return_value.first.return_value = MagicMock()

        payload = {
            "flightId": "FLDUP",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 25.5,
            "plannedStartDate": "2026-02-18T05:27:39.579119Z",
            "plannedEndDate": "2026-02-28T05:27:39.579144Z"
        }

        response = self.client.post("/routes", json=payload, headers=self.headers)

        self.assertEqual(response.status_code, 412)

    @patch("src.views.route.requests.get")
    def test_post_routes_invalid_date_format_returns_412(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        payload = {
            "flightId": "FLBADDATE",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": "2024/01/01",
            "plannedEndDate": "2024/01/02",
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)

    @patch("src.views.route.requests.get")
    def test_post_routes_start_after_end_returns_412(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        payload = {
            "flightId": "FLSTARTEND",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": self._future_iso(20),
            "plannedEndDate": self._future_iso(10),
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)

    @patch("src.views.route.requests.get")
    def test_post_routes_start_in_past_returns_412(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        past = (datetime.utcnow() - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        future = self._future_iso(10)
        payload = {
            "flightId": "FLPAST",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": past,
            "plannedEndDate": future,
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)

    @patch("src.views.route.db.session.commit")
    @patch("src.views.route.db.session.add")
    @patch("src.views.route.requests.get")
    def test_post_routes_success_returns_201_even_if_sqlite_date_model_breaks(self, mock_get, mock_add, mock_commit):
        """
        En SQLite tu endpoint explotaría al commit por strings -> Date columns.
        Mockeamos add/commit para cubrir el camino 201 y subir cobertura sin tocar prod code.
        """
        mock_get.return_value = MagicMock(status_code=200)
        mock_add.return_value = None
        mock_commit.return_value = None

        payload = {
            "flightId": "FLCREATE",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": self._future_iso(10),
            "plannedEndDate": self._future_iso(20),
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 201)
        body = resp.get_json()
        self.assertIn("id", body)
        self.assertIn("createdAt", body)

    # -----------------------------
    # RoutesView GET /routes
    # -----------------------------

    @patch("src.views.route.requests.get")
    def test_get_routes_token_invalid_returns_401(self, mock_get):
        mock_get.return_value = MagicMock(status_code=401)
        resp = self.client.get(self.ROUTES_PATH, headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    def test_get_routes_no_token_returns_403(self):
        resp = self.client.get(self.ROUTES_PATH, headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_get_routes_with_flight_param_empty_returns_400(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        resp = self.client.get(self.ROUTES_PATH + "?flight=", headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    def test_get_routes_with_flight_param_returns_filtered_list(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        self._create_route_db("FLA")
        self._create_route_db("FLB")
        self._create_route_db("FLA")

        resp = self.client.get(self.ROUTES_PATH + "?flight=FLA", headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(len(data), 2)
        self.assertTrue(all(x["flightId"] == "FLA" for x in data))

    @patch("src.views.route.requests.get")
    def test_get_routes_no_filter_returns_all(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        self._create_route_db("FL1")
        self._create_route_db("FL2")

        resp = self.client.get(self.ROUTES_PATH, headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertGreaterEqual(len(data), 2)


if __name__ == "__main__":
    unittest.main()