import uuid
from sqlalchemy import func

from ...domain.models.offer import Offer as DomainOffer
from ...models.offer import Offer as DbOffer


class OfferRepository:
    def __init__(self, session_factory):
        self._session_factory = session_factory

    @staticmethod
    def _to_uuid(value: str | uuid.UUID | None) -> uuid.UUID | None:
        """
        SQLAlchemy UUID(as_uuid=True) espera objetos uuid.UUID (especialmente en SQLite).
        Acepta str/uuid.UUID y devuelve uuid.UUID.
        """
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))

    @staticmethod
    def _to_str(value: uuid.UUID | str | None) -> str | None:
        if value is None:
            return None
        return str(value)

    def create(self, offer: DomainOffer) -> DomainOffer:
        db = self._session_factory()
        try:
            row = DbOffer(
                id=self._to_uuid(offer.id),
                postId=self._to_uuid(offer.postId),
                userId=self._to_uuid(offer.userId),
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

    def getById(self, offerId: str) -> DomainOffer | None:
        db = self._session_factory()
        try:
            row = (
                db.query(DbOffer)
                .filter(DbOffer.id == self._to_uuid(offerId))
                .one_or_none()
            )
            if row is None:
                return None

            return DomainOffer(
                id=self._to_str(row.id),
                postId=self._to_str(row.postId),
                userId=self._to_str(row.userId),
                description=row.description,
                size=row.size,
                fragile=bool(row.fragile),
                offer=int(row.offer),
                createdAt=row.createdAt,
            )
        finally:
            db.close()

    def deleteById(self, offerId: str) -> bool:
        db = self._session_factory()
        try:
            row = (
                db.query(DbOffer)
                .filter(DbOffer.id == self._to_uuid(offerId))
                .one_or_none()
            )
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
            total = db.query(func.count(DbOffer.id)).scalar()
            return int(total or 0)
        finally:
            db.close()

    def reset(self) -> None:
        db = self._session_factory()
        try:
            db.query(DbOffer).delete()
            db.commit()
        finally:
            db.close()

    def list(self, postId: str | None = None, userId: str | None = None):
        db = self._session_factory()
        try:
            query = db.query(DbOffer)

            if postId is not None:
                query = query.filter(DbOffer.postId == self._to_uuid(postId))

            if userId is not None:
                query = query.filter(DbOffer.userId == self._to_uuid(userId))

            rows = query.all()

            return [
                DomainOffer(
                    id=self._to_str(row.id),
                    postId=self._to_str(row.postId),
                    userId=self._to_str(row.userId),
                    description=row.description,
                    size=row.size,
                    fragile=bool(row.fragile),
                    offer=int(row.offer),
                    createdAt=row.createdAt,
                )
                for row in rows
            ]
        finally:
            db.close()
