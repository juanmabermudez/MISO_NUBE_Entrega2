from flask import Blueprint, jsonify, request
from ..assembly import build_create_offer_controller, buildCountOffersController, buildDeleteOfferController, buildGetOfferController, buildListOffersController, buildResetOffersController
from ..errors.errors import HttpError

router = Blueprint("offers", __name__)


def handle_http_error(error: Exception):
    if hasattr(error, "code") and hasattr(error, "description"):
        if error.code == 400:
            return "", 400
        if error.code == 404:
            return "", 404
        if error.code == 412:
            return jsonify({"msg": error.description}), 412
    raise error

def offerToDict(offer) -> dict:
    return {
        "id": offer.id,
        "postId": offer.postId,
        "description": offer.description,
        "size": offer.size,
        "fragile": offer.fragile,
        "offer": offer.offer,
        "createdAt": offer.createdAt.replace(microsecond=0).isoformat(),
        "userId": offer.userId,
    }


@router.post("/offers")
def create_offer():
    data = request.get_json(silent=True) or {}
    try:
        controller = build_create_offer_controller()
        created = controller.execute(data)
        return (
            jsonify(
                {
                    "id": created.id,
                    "userId": created.userId,
                    "createdAt": created.createdAt.replace(microsecond=0).isoformat(),
                }
            ),
            201,
        )
    except Exception as error:
        return handle_http_error(error)

@router.get("/offers/ping")
def ping():
    return "pong", 200

@router.get("/offers/<offerId>")
def getOffer(offerId: str):
    try:
        controller = buildGetOfferController()
        offer = controller.execute(offerId)
        return jsonify(offerToDict(offer)), 200
    except Exception as error:
        return handle_http_error(error)
    
@router.delete("/offers/<offerId>")
def deleteOffer(offerId: str):
    try:
        controller = buildDeleteOfferController()
        controller.execute(offerId)
        return jsonify({"msg": "la oferta fue eliminada"}), 200
    except Exception as error:
        return handle_http_error(error)

@router.get("/offers/count")
def countOffers():
    controller = buildCountOffersController()
    return jsonify({"count": controller.execute()}), 200

@router.post("/offers/reset")
def resetOffers():
    controller = buildResetOffersController()
    controller.execute()
    return jsonify({"msg": "Todos los datos fueron eliminados"}), 200

@router.get("/offers")
def listOffers():
    postParam = request.args.get("post")
    ownerParam = request.args.get("owner")

    try:
        controller = buildListOffersController()
        offers = controller.execute(post=postParam, owner=ownerParam)
        return jsonify([offerToDict(o) for o in offers]), 200
    except Exception as error:
        return handle_http_error(error)