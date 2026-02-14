from flask import Blueprint, jsonify, request
from ..controllers.rr003_controller import CreatePublicationController
from ..controllers.rf004_controller import CreateOfferController
from ..controllers.rf005_controller import GetPublicationController
from ..errors.errors import HttpError, BadRequest, Unauthorized, Forbidden, NotFound, PreconditionFailed, ServiceUnavailable

router = Blueprint('requirements', __name__)


def get_user_from_token():
    """Extract user ID from Authorization header."""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        raise Unauthorized("El token no está en la solicitud.")
    
    # For now, we'll extract the user_id from a Bearer token
    # In a real system, this would validate the JWT
    try:
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            raise Unauthorized("El token no es válido o está vencido.")
        token = parts[1]
        # In a real system, decode the JWT and get user_id
        # For now, we'll assume the token contains the user_id
        # You would need to call the users_app to validate the token
        return token[:36]  # Assume first 36 chars are the user_id
    except Exception:
        raise Unauthorized("El token no es válido o está vencido.")


@router.post('/rf003/posts')
def create_publication():
    """
    RF-003: Create a publication with its route.
    
    Request headers:
        Authorization: Bearer <token>
    
    Request body:
    {
        "flightId": str,
        "expireAt": str (ISO datetime),
        "plannedStartDate": str (ISO datetime),
        "plannedEndDate": str (ISO datetime),
        "origin": {"airportCode": str, "country": str},
        "destiny": {"airportCode": str, "country": str},
        "bagCost": float
    }
    
    Response (201 Created):
    {
        "data": {
            "id": str,
            "userId": str,
            "createdAt": str,
            "expireAt": str,
            "route": {"id": str, "createdAt": str}
        },
        "msg": str
    }
    """
    try:
        user_id = get_user_from_token()
        payload = request.get_json(force=True)
        
        if not payload:
            raise BadRequest("Request body es requerido")
        
        payload['userId'] = user_id
        result = CreatePublicationController.execute(payload)
        
        response = {
            "data": result,
            "msg": "Publicación creada exitosamente"
        }
        return jsonify(response), 201

    except Unauthorized as e:
        return jsonify({"msg": str(e.description)}), e.code
    except Forbidden as e:
        return jsonify({"msg": str(e.description)}), e.code
    except PreconditionFailed as e:
        return jsonify({"msg": str(e.description)}), e.code
    except ServiceUnavailable as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503
    except BadRequest as e:
        return jsonify({"msg": str(e.description)}), 400
    except Exception as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503


@router.post('/rf004/posts/<post_id>/offers')
def create_offer(post_id):
    """
    RF-004: Create an offer for a publication.
    
    Request headers:
        Authorization: Bearer <token>
    
    Request body:
    {
        "description": str,
        "size": "SMALL" | "MEDIUM" | "LARGE",
        "fragile": bool,
        "offer": float
    }
    
    Response (201 Created):
    {
        "data": {
            "id": str,
            "userId": str,
            "createdAt": str,
            "postId": str
        },
        "msg": str
    }
    """
    try:
        user_id = get_user_from_token()
        payload = request.get_json(force=True)
        
        if not payload:
            raise BadRequest("Request body es requerido")
        
        result = CreateOfferController.execute(post_id, payload, user_id)
        
        response = {
            "data": result,
            "msg": "Oferta creada exitosamente"
        }
        return jsonify(response), 201

    except Unauthorized as e:
        return jsonify({"msg": str(e.description)}), e.code
    except Forbidden as e:
        return {}, 403
    except NotFound as e:
        return {}, 404
    except PreconditionFailed as e:
        return jsonify({"msg": str(e.description)}), 412
    except ServiceUnavailable as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503
    except BadRequest as e:
        return {}, 400
    except Exception as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503


@router.get('/rf005/posts/<post_id>')
def get_publication(post_id):
    """
    RF-005: Get a publication with offers sorted by score.
    
    Request headers:
        Authorization: Bearer <token>
    
    Response (200 OK):
    {
        "data": {
            "id": str,
            "expireAt": str,
            "route": {...},
            "plannedStartDate": str,
            "plannedEndDate": str,
            "createdAt": str,
            "offers": [
                {
                    "id": str,
                    "userId": str,
                    "description": str,
                    "size": str,
                    "fragile": bool,
                    "offer": float,
                    "score": float or null,
                    "createdAt": str
                }
            ]
        },
        "msg": str
    }
    """
    try:
        user_id = get_user_from_token()
        result = GetPublicationController.execute(post_id, user_id)
        
        response = {
            "data": result,
            "msg": "Publicación consultada exitosamente"
        }
        return jsonify(response), 200

    except Unauthorized as e:
        return jsonify({"msg": str(e.description)}), e.code
    except Forbidden as e:
        return {}, 403
    except NotFound as e:
        return {}, 404
    except ServiceUnavailable as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503
    except Exception as e:
        return jsonify({"msg": "El servicio está temporalmente fuera de servicio."}), 503


@router.get('/health')
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200
