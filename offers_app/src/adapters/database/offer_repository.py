from domain.models.offer import Offer
from sqlalchemy import func
from models.offer import Offer


class OfferRepository:
    def __init__(self, session_factory):
        self._session_factory = session_factory

    def create(self, offer: Offer) -> Offer:
        db = self._session_factory()
        try:
            row = Offer(
                id=offer.id,
                postId=offer.postId,
                userId=offer.userId,
                description=offer.description,
                size=offer.size,
                fragile=offer.fragile,
                offer=offer.offer,
                createdAt=offer.createdAt,
            )
            db.add(row)
            db.commit()

            return offer
        finally:
            db.close()

    def getById(self, offerId: str) -> Offer | None:
        db = self._session_factory()
        try:
            row = db.query(Offer).filter(Offer.id == offerId).one_or_none()
            if row is None:
                return None

            return Offer(
                id=row.id,
                postId=row.postId,
                userId=row.userId,
                description=row.description,
                size=row.size,
                fragile=row.fragile,
                offer=row.offer,
                createdAt=row.createdAt,
            )
        finally:
            db.close()
    
    def deleteById(self, offerId: str) -> bool:
        db = self._session_factory()
        try:
            row = db.query(Offer).filter(Offer.id == offerId).one_or_none()
            if row is None:
                return False

            db.delete(row)
            db.commit()
            return True
        finally:
            db.close()

    def count(self) -> int:
        db = self._session_factory()
        try:
            total = db.query(func.count(Offer.id)).scalar()
            return int(total or 0)
        finally:
            db.close()

    def reset(self) -> None:
        db = self._session_factory()
        try:
            db.query(Offer).delete()
            db.commit()
        finally:
            db.close()

    def list(self, postId: str | None = None, userId: str | None = None):
        db = self._session_factory()
        try:
            query = db.query(Offer)

            if postId is not None:
                query = query.filter(Offer.postId == postId)

            if userId is not None:
                query = query.filter(Offer.userId == userId)

            rows = query.all()

            return [
                Offer(
                    id=row.id,
                    postId=row.postId,
                    userId=row.userId,
                    description=row.description,
                    size=row.size,
                    fragile=row.fragile,
                    offer=row.offer,
                    createdAt=row.createdAt,
                )
                for row in rows
            ]
        finally:
            db.close()