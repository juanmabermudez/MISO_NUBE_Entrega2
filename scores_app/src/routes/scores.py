from flask import Blueprint, jsonify, request
from ..assembly import build_create_score_controller, build_get_score_controller
from ..errors.errors import HttpError, BadRequest, NotFound
import json

router = Blueprint('scores', __name__, url_prefix='/scores')


@router.route('/', methods=['POST'])
def create_score():
    """
    Creates a new score for an offer.
    
    Request body:
    {
        "offer_id": "uuid of the offer",
        "offer_value": 100.50,
        "size": "MEDIUM",
        "fragile": false
    }
    
    Response (201 Created):
    {
        "data": {
            "id": "score uuid",
            "offer_id": "offer uuid",
            "score": 1500.0,
            "created_at": "2024-02-13T12:00:00"
        },
        "msg": "Score created successfully"
    }
    """
    try:
        payload = request.get_json()
        if not payload:
            raise BadRequest("Request body is required")

        offer_id = payload.get('offer_id')
        offer_value = payload.get('offer_value')
        size = payload.get('size')
        fragile = payload.get('fragile', False)

        if not offer_id:
            raise BadRequest("offer_id is required")
        if offer_value is None:
            raise BadRequest("offer_value is required")
        if not size:
            raise BadRequest("size is required")

        controller = build_create_score_controller()
        score_data = controller.create(offer_id, offer_value, size, fragile)

        response = {
            "data": score_data,
            "msg": "Score created successfully"
        }
        return jsonify(response), 201

    except BadRequest as e:
        response = {"msg": str(e.description)}
        return jsonify(response), e.code
    except Exception as e:
        response = {"msg": "Internal server error"}
        return jsonify(response), 500


@router.route('/offer/<offer_id>', methods=['GET'])
def get_score_by_offer(offer_id):
    """
    Retrieves the score for a specific offer.
    
    Path parameters:
        offer_id: UUID of the offer
    
    Response (200 OK):
    {
        "data": {
            "id": "score uuid",
            "offer_id": "offer uuid",
            "score": 1500.0,
            "created_at": "2024-02-13T12:00:00"
        },
        "msg": "Score retrieved successfully"
    }
    """
    try:
        controller = build_get_score_controller()
        score_data = controller.get_by_offer_id(offer_id)

        response = {
            "data": score_data,
            "msg": "Score retrieved successfully"
        }
        return jsonify(response), 200

    except NotFound as e:
        response = {"msg": str(e.description)}
        return jsonify(response), e.code
    except Exception as e:
        response = {"msg": "Internal server error"}
        return jsonify(response), 500


@router.route('/offer/<offer_id>/value', methods=['GET'])
def get_score_value(offer_id):
    """
    Retrieves only the score value for a specific offer.
    Returns null if score doesn't exist (resilient for RF-005).
    
    Path parameters:
        offer_id: UUID of the offer
    
    Response (200 OK):
    {
        "data": {
            "score": 1500.0
        },
        "msg": "Score value retrieved successfully"
    }
    
    Response when score doesn't exist (200 OK):
    {
        "data": {
            "score": null
        },
        "msg": "Score value retrieved successfully"
    }
    """
    try:
        controller = build_get_score_controller()
        score_value = controller.get_score_value(offer_id)

        response = {
            "data": {
                "score": score_value
            },
            "msg": "Score value retrieved successfully"
        }
        return jsonify(response), 200

    except Exception as e:
        response = {"msg": "Internal server error"}
        return jsonify(response), 500
