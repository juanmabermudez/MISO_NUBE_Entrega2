from controllers.create_offer import CreateOffer
from adapters.database.offer_repository import OfferRepository
from controllers.delete_offer import DeleteOffer
from controllers.get_offer import GetOffer
from controllers.count_offers import CountOffers
from controllers.list_offers import ListOffers
from controllers.reset_offers import ResetOffers
from session import Session


def build_create_offer_controller() -> CreateOffer:
    repo = OfferRepository(Session)
    return CreateOffer(repo)

def buildGetOfferController() -> GetOffer:
    repo = OfferRepository(Session)
    return GetOffer(repo)

def buildDeleteOfferController():
    repo = OfferRepository(Session)
    return DeleteOffer(repo)

def buildCountOffersController():
    repo = OfferRepository(Session)
    return CountOffers(repo)

def buildResetOffersController():
    repo = OfferRepository(Session)
    return ResetOffers(repo)

def buildListOffersController():
    repo = OfferRepository(Session)
    return ListOffers(repo)