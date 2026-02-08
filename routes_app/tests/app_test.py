import unittest
from src.app import create_app
from src.models.models import db

class TestApp(unittest.TestCase):

    def setUp(self):
        self.app = create_app("sqlite:///:memory:")
        self.app_context = self.app.app_context()
        self.app_context.push()

        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_create_app(self):
        response = self.client.get("/routes/ping")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, "pong")
