from datetime import datetime
from typing import Dict, Any
from uuid import uuid4
from ..services import RoutesService, PostsService
from ..errors.errors import BadRequest, PreconditionFailed


class CreatePublicationController:
    """
    RF-003: Create Publication
    Endpoint: POST /rf003/posts
    
    Creates a new publication with its associated route.
    """

    @staticmethod
    def execute(payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new publication (post).
        
        Request body:
        {
            "flightId": str,
            "expireAt": str (ISO datetime),
            "plannedStartDate": str (ISO datetime),
            "plannedEndDate": str (ISO datetime),
            "origin": {"airportCode": str, "country": str},
            "destiny": {"airportCode": str, "country": str},
            "bagCost": float,
            "userId": str (from token)
        }
        """
        # Validate required fields
        required_fields = ['flightId', 'expireAt', 'plannedStartDate', 'plannedEndDate', 
                          'origin', 'destiny', 'bagCost']
        for field in required_fields:
            if field not in payload:
                raise BadRequest(f"{field} es requerido")

        # Parse dates
        try:
            expire_at = datetime.fromisoformat(payload['expireAt'].replace('Z', '+00:00'))
            planned_start = datetime.fromisoformat(payload['plannedStartDate'].replace('Z', '+00:00'))
            planned_end = datetime.fromisoformat(payload['plannedEndDate'].replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            raise BadRequest("Formato de fecha inválido")

        now = datetime.utcnow()

        # Validate dates
        if planned_start <= now:
            raise PreconditionFailed("Las fechas del trayecto no son válidas")
        
        if planned_end <= planned_start:
            raise PreconditionFailed("Las fechas del trayecto no son válidas")
        
        if expire_at <= now or expire_at > planned_start:
            raise PreconditionFailed("La fecha expiración no es válida")

        # Create or get route
        route_data = {
            "flightId": payload['flightId'],
            "origin": payload['origin'],
            "destiny": payload['destiny'],
            "bagCost": payload['bagCost'],
            "plannedStartDate": planned_start.isoformat(),
            "plannedEndDate": planned_end.isoformat()
        }
        
        route = RoutesService.get_or_create_route(route_data)

        # Create post
        post_data = {
            "routeId": route['id'],
            "userId": payload.get('userId'),
            "expireAt": expire_at.isoformat()
        }
        
        created_post = PostsService.create_post(post_data)

        return {
            "id": created_post['id'],
            "userId": created_post['userId'],
            "createdAt": created_post['createdAt'],
            "expireAt": created_post.get('expireAt'),
            "route": {
                "id": route['id'],
                "createdAt": route.get('createdAt')
            }
        }
