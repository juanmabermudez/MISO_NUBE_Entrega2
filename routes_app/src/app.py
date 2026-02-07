from flask_restful import Api
from sqlalchemy import DDL
from routes_app.src.models.models import db
from routes_app.src.views.route import RoutesView, RouteView, CountView
from routes_app.src.views.ping import PingView
from routes_app.src.views.db_reset import DBResetView
from flask import Flask
import logging
import os

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

def get_database_url():
    #Contructs the database and returns the URL for SQLAlchemy

    db_user = os.environ['DB_USER']
    db_pass = os.environ['DB_PASSWORD']
    db_host = os.environ['DB_HOST']
    db_port = os.environ['DB_PORT']
    db_name = os.environ['DB_NAME']

    return f'postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}'


def create_flask_app(db_dir='postgresql://admin:admin@routes_db:5432/routes_db'):
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_dir
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    
    api = Api(app, prefix='/routes')
    api.add_resource(RoutesView,'')
    api.add_resource(RouteView,'?flight=<string:flightId>') #TODO: implementar en routesview
    api.add_resource(RouteView, '/<string:route_id>')
    api.add_resource(CountView, '/count')
    api.add_resource(PingView, '/ping')
    api.add_resource(DBResetView, '/reset')






if __name__ == 'main':
    db_dir = get_database_url()
    print(db_dir)
    app = create_flask_app(db_dir)
    app.run(debug=True, port= 3002, host='0.0.0.0')