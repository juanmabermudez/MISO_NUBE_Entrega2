import unittest
from flask import Flask
from flask_restful import Api
from src.models.models import db
from src.views.route import RoutesView, RouteView
from src.views.ping import PingView
from src.views.db_reset import DBResetView
from src.app import create_flask_app

class TestApp(unittest.TestCase):
    def setUp(self):
        self.app = create_flask_app('sqlite:///:memory:')
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_create_flask_app(self):
        response = self.client.get('/routes/ping')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, 'pong')

if __name__ == '__main__':
    unittest.main()