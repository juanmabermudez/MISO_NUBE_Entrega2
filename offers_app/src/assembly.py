from .controllers.create_offer import CreateOffer
from .adapters.database.offer_repository import OfferRepository
from .controllers.delete_offer import DeleteOffer
from .controllers.get_offer import GetOffer
from .controllers.count_offers import CountOffers
from .controllers.list_offers import ListOffers
from .controllers.reset_offers import ResetOffers
from src.db import get_session_factory


def build_create_offer_controller() -> CreateOffer:
    repo = OfferRepository(get_session_factory())
    return CreateOffer(repo)

def buildGetOfferController() -> GetOffer:
    repo = OfferRepository(get_session_factory())
    return GetOffer(repo)

def buildDeleteOfferController():
    repo = OfferRepository(get_session_factory())
    return DeleteOffer(repo)

def buildCountOffersController():
    repo = OfferRepository(get_session_factory())
    return CountOffers(repo)

def buildResetOffersController():
    repo = OfferRepository(get_session_factory())
    return ResetOffers(repo)

def buildListOffersController():
    repo = OfferRepository(get_session_factory())
    return ListOffers(repo)