from flask_sqlalchemy import SQLAlchemy
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

db = SQLAlchemy()

class Route(db.Model):
    __tablename__ = 'route'
    id = db.Column(db.String(36), primary_key=True)
    flightId = db.Column(db.String(50), nullable=False, unique=True)
    sourceAirportCode = db.Column(db.String(50), nullable=False)
    sourceCountry = db.Column(db.String(50), nullable=False)
    destinyAirportCode = db.Column(db.String(50), nullable=False)
    destinyCountry = db.Column(db.String(50), nullable=False)
    bagCost = db.Column(db.Float, nullable=False)
    plannedStartDate = db.Column(db.String(100), nullable=False)
    plannedEndDate = db.Column(db.String(100), nullable=False)
    createdAt = db.Column(db.String(100), nullable=False)
    updatedAt = db.Column(db.String(100), nullable=True)

class RouteSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Route
        include_relationships = True
        load_instance = True