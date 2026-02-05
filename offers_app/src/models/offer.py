import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
from marshmallow import Schema, fields

Base = declarative_base()

ALLOWED_SIZES = {"LARGE", "MEDIUM", "SMALL"}


def utc_now_no_microseconds() -> datetime:
    # Usado en tests
    return datetime.now(timezone.utc).replace(microsecond=0)


def to_iso_utc(dt: datetime) -> str:
    if dt.tzinfo is None:
        return dt.strftime("%Y-%m-%dT%H:%M:%S")
    return dt.astimezone(timezone.utc).replace(tzinfo=None).strftime("%Y-%m-%dT%H:%M:%S")


class Offer(Base):
    __tablename__ = "offers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    postId = Column(UUID(as_uuid=True), nullable=False)
    userId = Column(UUID(as_uuid=True), nullable=False)
    description = Column(String, nullable=False)
    size = Column(String, nullable=False)  # "LARGE" | "MEDIUM" | "SMALL"
    fragile = Column(Boolean, nullable=False)
    offer = Column(Integer, nullable=False)
    createdAt = Column(DateTime(timezone=True), nullable=False, default=utc_now_no_microseconds)

    def to_dict(self) -> dict:
        # Usado en el /offers GET
        return {
            "id": str(self.id),
            "postId": str(self.postId),
            "description": self.description,
            "size": self.size,
            "fragile": bool(self.fragile),
            "offer": int(self.offer),
            "createdAt": to_iso_utc(self.createdAt),
            "userId": str(self.userId),
        }

    def to_created_response(self) -> dict:
        # Usado en el /offers POST
        return {
            "id": str(self.id),
            "userId": str(self.userId),
            "createdAt": to_iso_utc(self.createdAt),
        }


class OfferSchema(Schema):
    """
    Marshmallow schema for serializing Offers.
    For validation rules (400 vs 412), it's usually easier to enforce in the route/controller
    because you need different status codes for different errors.
    """
    id = fields.UUID(dump_only=True)
    postId = fields.UUID(required=True)
    userId = fields.UUID(required=True)
    description = fields.String(required=True)
    size = fields.String(required=True)
    fragile = fields.Boolean(required=True)
    offer = fields.Integer(required=True)
    createdAt = fields.Method("dump_created_at", dump_only=True)

    def dump_created_at(self, obj):
        return to_iso_utc(obj.createdAt)
