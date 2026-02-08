import os
import unittest
import uuid
from datetime import datetime, timedelta

from unittest.mock import patch, MagicMock

from src.app import create_app
from src.models.models import db, Route

# Importamos funciones para cubrirlas directamente también
from src.views.route import validate_token_exists, validate_valid_token


class TestRoutesCoverage(unittest.TestCase):
    """
    Tests de cobertura para src/views/route.py
    Ajusta los endpoints si en tu create_app tienen paths diferentes.
    """

    ROUTES_PATH = "/routes"                # RoutesView: POST/GET
    ROUTE_BY_ID_PATH = "/routes/{id}"      # RouteView: GET/DELETE
    FLIGHT_PATH = "/routes/flight/{fid}"   # FlightView: GET (ajusta si es distinto)

    def setUp(self):
        os.environ["USERS_PATH"] = "http://mock-users"

        self.app = create_app("sqlite:///:memory:")
        self.client = self.app.test_client()

        self.headers = {"Authorization": "Bearer test-token"}
        self.no_headers = {}

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def _future_iso(self, days=10):
        # Formato que espera tu endpoint: "%Y-%m-%dT%H:%M:%S.%fZ"
        dt = datetime.utcnow() + timedelta(days=days)
        return dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    def _create_route_db(self, flight_id="FL123"):
        with self.app.app_context():
            rt = Route(
                id=str(uuid.uuid4()),
                flightId=flight_id,
                sourceAirportCode="BOG",
                sourceCountry="CO",
                destinyAirportCode="MDE",
                destinyCountry="CO",
                bagCost=25.5,
                plannedStartDate=self._future_iso(10),
                plannedEndDate=self._future_iso(20),
                createdAt=datetime.utcnow().isoformat(),
                updatedAt=None
            )
            db.session.add(rt)
            db.session.commit()
            return rt

    # -----------------------------
    # Unit tests de funciones helper
    # -----------------------------

    def test_validate_token_exists_false_when_missing(self):
        self.assertFalse(validate_token_exists({}))

    def test_validate_token_exists_true_when_present(self):
        self.assertTrue(validate_token_exists({"Authorization": "Bearer x"}))

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_true_when_requests_200(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        ok = validate_valid_token({"Authorization": "Bearer x"})
        self.assertTrue(ok)
        mock_get.assert_called_once()

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_false_when_requests_not_200(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_get.return_value = mock_resp

        ok = validate_valid_token({"Authorization": "Bearer x"})
        self.assertFalse(ok)
        mock_get.assert_called_once()

    @patch("src.views.route.requests.get")
    def test_validate_valid_token_returns_true_when_token_none(self, mock_get):
        # Según tu código: si no hay token en headers -> retorna True (raro, pero hay que cubrirlo)
        ok = validate_valid_token({})
        self.assertTrue(ok)
        mock_get.assert_not_called()

    # -----------------------------
    # RouteView GET /routes/<id>
    # -----------------------------

    def test_get_route_invalid_uuid_returns_400(self):
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id="not-a-uuid"), headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    def test_get_route_no_token_returns_403(self):
        some_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=some_id), headers={})
        self.assertEqual(resp.status_code, 403)
        self.assertIn("No hay token", resp.get_data(as_text=True))

    @patch("src.views.route.requests.get")
    def test_get_route_token_invalid_returns_401(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_get.return_value = mock_resp

        some_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=some_id), headers=self.headers)
        self.assertEqual(resp.status_code, 401)
        self.assertIn("vencido", resp.get_data(as_text=True).lower())

    @patch("src.views.route.requests.get")
    def test_get_route_not_found_returns_404(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        fake_id = str(uuid.uuid4())
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=fake_id), headers=self.headers)
        self.assertEqual(resp.status_code, 404)

    @patch("src.views.route.requests.get")
    def test_get_route_success_returns_200_and_body(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        rt = self._create_route_db("FL999")
        resp = self.client.get(self.ROUTE_BY_ID_PATH.format(id=rt.id), headers=self.headers)

        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["flightId"], "FL999")
        self.assertEqual(data["sourceAirportCode"], "BOG")
        self.assertEqual(data["destinyAirportCode"], "MDE")

    # -----------------------------
    # RouteView DELETE /routes/<id>
    # -----------------------------

    def test_delete_route_no_token_returns_403(self):
        some_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=some_id), headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_delete_route_token_invalid_returns_401(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_get.return_value = mock_resp

        some_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=some_id), headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    @patch("src.views.route.requests.get")
    def test_delete_route_invalid_uuid_returns_400(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id="bad-uuid"), headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    def test_delete_route_not_found_returns_404(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        fake_id = str(uuid.uuid4())
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=fake_id), headers=self.headers)
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(resp.get_json()["msg"], "El trayecto no existe")

    @patch("src.views.route.requests.get")
    def test_delete_route_success_returns_200_and_deletes(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        rt = self._create_route_db("FLDEL")
        resp = self.client.delete(self.ROUTE_BY_ID_PATH.format(id=rt.id), headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["msg"], "el trayecto fue eliminado")

        # Verificar que realmente se borró
        with self.app.app_context():
            still = Route.query.filter_by(id=rt.id).first()
            self.assertIsNone(still)

    # -----------------------------
    # RoutesView POST /routes
    # -----------------------------

    def test_post_routes_no_token_returns_403(self):
        payload = {"flightId": "FL1"}
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_post_routes_token_invalid_returns_401(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_get.return_value = mock_resp

        payload = {"flightId": "FL1"}
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    @patch("src.views.route.requests.get")
    def test_post_routes_missing_fields_returns_400(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        payload = {"flightId": "FL1"}  # faltan campos requeridos
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    def test_post_routes_duplicate_flightid_returns_412(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        self._create_route_db("FLDUP")

        payload = {
            "flightId": "FLDUP",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": self._future_iso(10),
            "plannedEndDate": self._future_iso(20),
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)

    @patch("src.views.route.requests.get")
    def test_post_routes_invalid_date_format_returns_412(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        payload = {
            "flightId": "FLBADDATE",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": "2024/01/01",  # formato malo
            "plannedEndDate": "2024/01/02",
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)
        self.assertIn("no son validas", resp.get_json()["msg"].lower())

    @patch("src.views.route.requests.get")
    def test_post_routes_start_after_end_returns_412(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        start = self._future_iso(20)
        end = self._future_iso(10)

        payload = {
            "flightId": "FLSTARTEND",
            "sourceAirportCode": "BOG",
            "sourceCountry": "CO",
            "destinyAirportCode": "MDE",
            "destinyCountry": "CO",
            "bagCost": 10,
            "plannedStartDate": start,
            "plannedEndDate": end,
        }
        resp = self.client.post(self.ROUTES_PATH, json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 412)

    @patch("src.views.route.requests.get")
    def test_post_routes_start_in_past_returns_412(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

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

    @patch("src.views.route.requests.get")
    def test_post_routes_success_returns_201_and_persists(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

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

        with self.app.app_context():
            rt = Route.query.filter_by(id=body["id"]).first()
            self.assertIsNotNone(rt)
            self.assertEqual(rt.flightId, "FLCREATE")

    # -----------------------------
    # RoutesView GET /routes
    # -----------------------------

    @patch("src.views.route.requests.get")
    def test_get_routes_token_invalid_returns_401(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_get.return_value = mock_resp

        resp = self.client.get(self.ROUTES_PATH, headers=self.headers)
        self.assertEqual(resp.status_code, 401)

    def test_get_routes_no_token_returns_403(self):
        # Ojo: tu código evalúa validate_valid_token antes de validate_token_exists,
        # pero como token=None, validate_valid_token devuelve True -> luego cae al 403.
        resp = self.client.get(self.ROUTES_PATH, headers={})
        self.assertEqual(resp.status_code, 403)

    @patch("src.views.route.requests.get")
    def test_get_routes_with_flight_param_empty_returns_400(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        resp = self.client.get(self.ROUTES_PATH + "?flight=", headers=self.headers)
        self.assertEqual(resp.status_code, 400)

    @patch("src.views.route.requests.get")
    def test_get_routes_with_flight_param_returns_filtered_list(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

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
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        self._create_route_db("FL1")
        self._create_route_db("FL2")

        resp = self.client.get(self.ROUTES_PATH, headers=self.headers)
        self.assertEqual(resp.status_code, 200)

        data = resp.get_json()
        self.assertGreaterEqual(len(data), 2)

    # -----------------------------
    # FlightView GET /routes/flight/<flight_id>
    # -----------------------------

    @patch("src.views.route.requests.get")
    def test_flight_view_by_id_not_found_returns_404(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        resp = self.client.get(self.FLIGHT_PATH.format(fid="NOPE"), headers=self.headers)
        self.assertEqual(resp.status_code, 404)

    @patch("src.views.route.requests.get")
    def test_flight_view_by_id_returns_200(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        self._create_route_db("FLX")
        self._create_route_db("FLX")
        self._create_route_db("FLY")

        resp = self.client.get(self.FLIGHT_PATH.format(fid="FLX"), headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(len(data), 2)
        self.assertTrue(all(x["flightId"] == "FLX" for x in data))


if __name__ == "__main__":
    unittest.main()