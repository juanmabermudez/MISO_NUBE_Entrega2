import unittest
from flask import Flask
from flask_restful import Api
from src.views.ping import PingView

class TestPingView(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.api = Api(self.app)
        self.api.add_resource(PingView, '/ping')
        self.client = self.app.test_client()

    def test_ping_view(self):
        response = self.client.get('/ping')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()