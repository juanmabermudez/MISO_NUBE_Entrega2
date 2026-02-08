from src.models.models import db, RouteSchema, Route
from flask_restful import Resource

route_schema = RouteSchema()

class DBResetView(Resource):
    def post(self):
        # Limpia la base de datos del servicio de rutas
        db.session.query(Route).delete()
        db.session.commit()
        # Crear la tabla de rutas nuevamente
        return {"message": "Routes data base deleted successfully"}, 200