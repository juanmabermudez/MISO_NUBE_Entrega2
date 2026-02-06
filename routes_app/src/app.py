from flask_restful import Api
from sqlalchemy import DDL
from routes_app.src.models.models import db
from routes_app.src.views.route import RoutesView, RouteView
from routes_app.src.views.ping import PingView
from routes_app.src.views.db_reset import DBResetView
from flask import Flask
import logging
import os

logging.basicConfig()