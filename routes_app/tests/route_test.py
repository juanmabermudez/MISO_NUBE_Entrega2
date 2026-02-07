import unittest
from unittest.mock import patch, MagicMock, Mock
from flask import Flask
from flask.testing import FlaskClient
from flask_restful import Api
from src.views.route import RouteView, RoutesView
from src.models.models import Route, db, RouteSchema
from datetime import datetime, timedelta
import os


class TestRoutesView(unittest.TestCase):
    def setUp(self):
        print('setUp')
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Use an in-memory SQLite database for testing
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.app_context().push()
        db.init_app(self.app)
        self.api = Api(self.app,  prefix='/routes')
        self.api.add_resource(RouteView, '/<string:route_id>')
        self.api.add_resource(RoutesView, '')
        self.client = self.app.test_client()
        os.environ['USERS_PATH'] = 'http://mock_users_path'

    @patch('requests.get')
    def test_post_invalid_token(self, mock_get):
        # 401	El token no es válido o está vencido.	N/A
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response
        test_data = {
            "flightId": "FL222",
            "sourceAirportCode": "JFK",
            "sourceCountry": "USA",
            "destinyAirportCode": "LAX",
            "destinyCountry": "USA",
            "bagCost": 50.0,
            "plannedStartDate": (datetime.now() + timedelta(days=1)).isoformat()+"Z",
            "plannedEndDate": (datetime.now() + timedelta(days=1, hours=3)).isoformat()+"Z"
        }
        headers = {'Authorization': 'mock_my_wrong_token'}
        response = self.client.post('/routes', json=test_data, headers=headers)
        self.assertEqual(response.status_code, 401)

    def test_post_no_token(self):
        # 403	No hay token en la solicitud	N/A
        test_data = {
            "flightId": "FL222",
            "sourceAirportCode": "JFK",
            "sourceCountry": "USA",
            "destinyAirportCode": "LAX",
            "destinyCountry": "USA",
            "bagCost": 50.0,
            "plannedStartDate": (datetime.now() + timedelta(days=1)).isoformat()+"Z",
            "plannedEndDate": (datetime.now() + timedelta(days=1, hours=3)).isoformat()+"Z"
        }
        response = self.client.post('/routes', json=test_data)
        self.assertEqual(response.status_code, 403)

    @patch('requests.get')
    def test_post_miss_field(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        # 400	En el caso que alguno de los campos no esté presente en la solicitud.	N/A
        test_data = {
            "flightId": "FL123",
            "sourceAirportCode": "JFK",
            "sourceCountry": "USA",
            "destinyAirportCode": "LAX",
            "plannedStartDate": "2022-08-01T21:20:53.214Z",
            "plannedEndDate": "2022-08-02T21:20:53.214Z"
        }
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.post('/routes', json=test_data, headers=headers)
        self.assertEqual(response.status_code, 400)

    @patch('requests.get')
    @patch.object(Route, 'query')
    def test_post_invalid_flight_id(self, mock_query, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        # 412	En el caso que el flightId ya existe.	N/A
        mock_route1 = MagicMock()
        mock_route1.id = '12345678-1234-5678-1234-567812345678'
        mock_route1.flightid = 'FL123'
        mock_route1.sourceairportcode = 'JFK'
        mock_route1.destinyairportcode = 'LAX'
        mock_route1.bagcost = 50.0
        mock_route1.plannedstartdate = '2022-08-01T21:20:53.214Z'
        mock_route1.plannedenddate = '2022-08-02T21:20:53.214Z'
        mock_query.filter_by.return_value.first.return_value = [mock_route1]
        test_data = {
                "flightId": "FL123",
                "sourceAirportCode": "JFK",
                "sourceCountry": "USA",
                "destinyAirportCode": "LAX",
                "destinyCountry": "USA",
                "bagCost": 50.0,
                "plannedStartDate": "2022-08-01T21:20:53.214Z",
                "plannedEndDate": "2022-08-02T21:20:53.214Z"
            }
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.post('/routes', json=test_data, headers=headers)
        self.assertEqual(response.status_code, 412)

    @patch('requests.get')
    @patch.object(Route, 'query')
    def test_post_invalid_dates(self, mock_query, mock_get):
        # 412	En el caso que la fecha de inicio y fin del trayecto no sean válidas; fechas en el pasado o no consecutivas.
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_query.filter_by.return_value.first.return_value = []
        test_data = {
                "flightId": "FL123",
                "sourceAirportCode": "JFK",
                "sourceCountry": "USA",
                "destinyAirportCode": "LAX",
                "destinyCountry": "USA",
                "bagCost": 50.0,
                "plannedStartDate": "2022-08-01TINVALID",
                "plannedEndDate": "2022-08-02T21:20INVALID"
        }
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.post('/routes', json=test_data, headers=headers)
        self.assertEqual(response.status_code, 412)
        self.assertEqual(response.json, {
            "msg": "Las fechas del trayecto no son válidas"
        })

    @patch('requests.get')
    @patch.object(db.session, 'add')
    @patch.object(Route, 'query')
    def test_post_valid_route(self, mock_query, mock_add, mock_get):
        # 201	En el caso que el trayecto se haya creado con éxito
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_query.filter_by.return_value.first.return_value = None
        test_data = {
                "flightId": "FL222",
                "sourceAirportCode": "JFK",
                "sourceCountry": "USA",
                "destinyAirportCode": "LAX",
                "destinyCountry": "USA",
                "bagCost": 50.0,
                "plannedStartDate": (datetime.now() + timedelta(days=1)).isoformat()+"Z",
                "plannedEndDate": (datetime.now() + timedelta(days=1, hours=3)).isoformat()+"Z"
            }
        new_route = Mock(spec=Route)
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.post('/routes', json=test_data, headers=headers)
        self.assertEqual(response.status_code, 201)

    @patch('requests.get')
    @patch.object(Route, 'query')
    @patch.object(RouteSchema, 'dump')
    def test_get_invalid_flight_id(self, mock_dump, mock_query, mock_get):
        # 404 If the flight ID does not exist
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_query.filter_by.return_value.first.return_value = []
        mock_dump.return_value = {}

        headers = {'Authorization': 'mock_my_token'}
        response = self.client.get('/routes?flight=', headers=headers)
        self.assertEqual(response.status_code, 400)

    @patch('requests.get')
    @patch.object(Route, 'query')
    @patch.object(RouteSchema, 'dump')
    def test_get_valid_flight_id(self, mock_dump, mock_query, mock_get):
        # 200 If the flight ID exists
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_query.filter_by.return_value.first.return_value = MagicMock()
        mock_dump.return_value = {"flightId": "FL123"}

        headers = {'Authorization': 'mock_my_token'}
        response = self.client.get('/routes?flight=FL123', headers=headers)
        self.assertEqual(response.status_code, 200)


class TestRouteView(unittest.TestCase):
    def setUp(self):
        print('setUp')
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Use an in-memory SQLite database for testing
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.app_context().push()
        db.init_app(self.app)
        self.api = Api(self.app,  prefix='/routes')
        self.api.add_resource(RouteView, '/<string:route_id>')
        self.api.add_resource(RoutesView, '')
        self.client = self.app.test_client()
        os.environ['USERS_PATH'] = 'http://mock_users_path'


    @patch('requests.get')
    @patch.object(Route, 'query')
    @patch.object(RouteSchema, 'dump')
    def test_get_route(self, mock_dump, mock_query, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_route = MagicMock()
        mock_route.id = '12345678-1234-5678-1234-567812345678'
        mock_query.filter_by.return_value.first.return_value = mock_route
        # route_schema.dump(route)
        mock_dump.return_value = {}
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.get('/routes/12345678-1234-5678-1234-567812345678', headers=headers)
        self.assertEqual(response.status_code, 200)
        
    @patch('requests.get')
    @patch.object(Route, 'query')
    @patch.object(db.session, 'delete')
    def test_delete_route(self, mock_delete, mock_query, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        mock_route = MagicMock()
        mock_route.id = '12345678-1234-5678-1234-567812345678'
        mock_query.filter_by.return_value.first.return_value = mock_route
        headers = {'Authorization': 'mock_my_token'}
        response = self.client.delete('/routes/12345678-1234-5678-1234-567812345678', headers=headers)
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
