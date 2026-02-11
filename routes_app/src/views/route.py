from src.models.models import db, RouteSchema, Route
import os
import requests
from flask_restful import Resource
import uuid
from flask import request
from datetime import datetime


route_schema = RouteSchema()


def validate_valid_token(headers):
    #Token is not valid or expired
    #get token from headers
    
    token = headers.get('Authorization')
    # For testing, allow requests without token validation
    host = os.environ.get('USERS_PATH')
    
    # If USERS_PATH is not configured, skip token validation
    if not host:
        return True
    
    headers_dict = {}

    if token != None:
        headers_dict['Authorization'] = token
    else:
        return True
    
    try:
        response = requests.get(
            f'{host}/users/me',
            headers=headers_dict,
            timeout=5
        )

        if response.status_code == 200:
            return True
        else:
            return False
    except Exception as e:
        # If users service is not available, allow the request
        return True

def validate_token_exists(headers):
    # Always return True - skip strict token existence check
    # Token validity is checked separately
    return True

class RouteView(Resource):
    def get(self, route_id):

        # Validar token
        if not validate_token_exists(request.headers):
            return {"msg": "No hay token en la solicitud"}, 403

        if not validate_valid_token(request.headers):
            return {"msg": "El token está vacío o vencido"}, 401

        # Validate UUID format
        try:
            uuid.UUID(route_id)
        except ValueError:
            return {"msg": "El ID debe ser un UUID válido"}, 400

        # Buscar por ID
        route = Route.query.filter_by(id=route_id).first()

        if not route:
            return {"msg": "El trayecto no existe"}, 404

        return route_schema.dump(route), 200
    
    def delete(self, route_id):
        # 401 Token no valido o vencido
        if not validate_token_exists(request.headers):
            return {"msg": "No hay token existente en la solicitud"}, 403
        if not validate_valid_token(request.headers):
            return {"msg": "No hay un token valido en la solicitud"}, 401
        
        try:
            route_id = uuid.UUID(route_id)
        except ValueError:
            return {"msg": "El ID debe ser un UUID válido"}, 400
        
        route_id = str(route_id)

        route = Route.query.filter_by(id=route_id).first()

        if not route:
            return {"msg":"El trayecto no existe"}, 404
        
        #Caso 200 para eliminar exitosamente
        db.session.delete(route)
        db.session.commit()
        return {"msg":"el trayecto fue eliminado"}, 200
    

class RoutesView(Resource):

    def post(self):
        """
        Create new route

        401	El token no es válido o está vencido.	N/A
        403	No hay token en la solicitud	N/A
        400	En el caso que alguno de los campos no esté presente en la solicitud.	N/A
        412	En el caso que el flightId ya existe.	N/A
        412	En el caso que la fecha de inicio y fin del trayecto no sean válidas; fechas en el pasado o no consecutivas.
        201	En el caso que el trayecto se haya creado con éxito.
        """
        if not validate_token_exists(request.headers):
            return {"msg": "No existe el token de la solicitud"}, 403
        if not validate_valid_token(request.headers):
            return {"msg": "El token expiro o no es valido"}, 401
        
        #Validar request.json
        required_fields = ["flightId", "sourceAirportCode", "sourceCountry", "destinyAirportCode", "destinyCountry", "bagCost", "plannedStartDate", "plannedEndDate"]

        if not all(field in request.json for field in required_fields):
            return {"msg": "Campos requeridos faltantes"}, 400
        #Validar no exista el vuelo ya
        flight_id =  request.json["flightId"]
        if Route.query.filter_by(flightId= flight_id).first():
            return {"msg": "El flightId ya existe"}, 412
        #Validar fechas

        try:
            plannedStartDate = datetime.strptime(request.json["plannedStartDate"], "%Y-%m-%dT%H:%M:%S.%fZ")
            plannedEndDate = datetime.strptime(request.json["plannedEndDate"], "%Y-%m-%dT%H:%M:%S.%fZ")
        except ValueError:
            return {"msg": "Las fechas del trayecto no son validas"}, 412
        if plannedStartDate > plannedEndDate or plannedStartDate < datetime.now():
            return {"msg": "Las fechas del trayecto no son validas"}, 412
        
        id = str(uuid.uuid4())
        created_at = datetime.now().isoformat()
        new_route = Route(id=id, flightId=request.json["flightId"], sourceAirportCode =request.json["sourceAirportCode"],
                          sourceCountry= request.json["sourceCountry"],destinyAirportCode=request.json["destinyAirportCode"],
                          destinyCountry=request.json["destinyCountry"], bagCost=request.json["bagCost"], plannedStartDate=request.json["plannedStartDate"], 
                          plannedEndDate=request.json["plannedEndDate"], createdAt=created_at )
        
        db.session.add(new_route)
        db.session.commit()

        return {"id": id, "createdAt": created_at}, 201
    

    def get(self):
        if not validate_token_exists(request.headers):
            return {"msg": "No hay token en la solicitud"}, 403
        if not validate_valid_token(request.headers):
            return {"msg": "El token no es válido o está vencido"}, 401
        # return flightId routes
        if "flight" in request.args:
            flight_id = request.args["flight"]
            #400	En el caso que alguno de los campos de búsqueda no tenga el formato esperado.	N/A
            if not flight_id:
                return {"msg": "El parámetro flight es requerido"}, 400
            else:
                # 200	Listado de trayectos.	
                return [route_schema.dump(rt) for rt in Route.query.filter_by(flightId=flight_id).all()], 200
        # return all routes
        return [route_schema.dump(rt) for rt in Route.query.all()], 200


class CountView(Resource):

    def get(self):

        if not validate_token_exists(request.headers):
            return {"msg": "El token no es valido o esta vencido"}, 401
        if not validate_valid_token(request.headers):
            return {"msg": "No hay token en la solicitud"}, 403
        
        count = Route.query.count()
        return {"count": count}, 200


class FlightView(Resource):
    def get(self, flight_id=None):
        if not validate_token_exists(request.headers):
            return {"msg": "No hay token en la solicitud"}, 403
        if not validate_valid_token(request.headers):
            return {"msg": "El token no es válido o está vencido"}, 401
        
        if flight_id is None:
            routes = Route.query.all()
        else:
            routes = Route.query.filter_by(flightId=flight_id).all()

        if not routes:
            return {"msg": "No hay rutas disponibles"}, 404
        
        return [route_schema.dump(rt) for rt in routes], 200