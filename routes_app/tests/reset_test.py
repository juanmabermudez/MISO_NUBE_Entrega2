import unittest
from src.models.models import db, Route
from flask_restful import Resource
from unittest.mock import patch, MagicMock, Mock
from src.views.db_reset import DBResetView
from flask import Flask
from flask_restful import Api

class TestDBResetView(unittest.TestCase):

    def setUp(self):
        print('setUp')
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'  # Use an in-memory SQLite database for testing
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        self.app.app_context().push()
        db.init_app(self.app)
        self.api = Api(self.app)
        self.api.add_resource(DBResetView, '/reset')
        self.client = self.app.test_client()

    @patch.object(db.session, 'query')
    def test_post(self, mock_session):
        mock_delete = MagicMock()
        mock_query = MagicMock()
        mock_query.delete = mock_delete
        mock_session.query.return_value = mock_query
        response = self.client.post('/reset')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
