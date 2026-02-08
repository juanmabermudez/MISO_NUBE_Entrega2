import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import Column, String, DateTime
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import declarative_base
import hashlib
import os


class GUID(TypeDecorator):
    """Platform-independent GUID type that uses CHAR(32), storing as stringified hex values."""
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID())
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value)
        else:
            if not isinstance(value, uuid.UUID):
                return str(uuid.UUID(value))
            return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        if not isinstance(value, uuid.UUID):
            return uuid.UUID(value)
        return value


Base = declarative_base()


def utc_now_no_microseconds() -> datetime:
    """Return current UTC time without microseconds"""
    return datetime.now(timezone.utc).replace(microsecond=0)


def to_iso_utc(dt: datetime) -> str:
    """Convert datetime to ISO 8601 format (UTC)"""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.strftime("%Y-%m-%dT%H:%M:%S")
    return dt.astimezone(timezone.utc).replace(tzinfo=None).strftime("%Y-%m-%dT%H:%M:%S")


def hash_password(password: str, salt: str) -> str:
    """Hash password with salt using SHA-256"""
    return hashlib.sha256((password + salt).encode()).hexdigest()


class User(Base):
    __tablename__ = "users"

    id = Column(GUID(), primary_key=True, default=uuid.uuid4)
    username = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    phoneNumber = Column(String, nullable=True)
    dni = Column(String, nullable=True)
    fullName = Column(String, nullable=True)
    password = Column(String, nullable=False)
    salt = Column(String, nullable=False)
    token = Column(String, nullable=True)
    status = Column(String, nullable=False, default="POR_VERIFICAR")  # POR_VERIFICAR, NO_VERIFICADO, VERIFICADO
    expireAt = Column(DateTime(timezone=True), nullable=True)
    createdAt = Column(DateTime(timezone=True), nullable=False, default=utc_now_no_microseconds)
    updatedAt = Column(DateTime(timezone=True), nullable=False, default=utc_now_no_microseconds, onupdate=utc_now_no_microseconds)

    def set_password(self, password: str) -> None:
        """Set password with salt"""
        self.salt = uuid.uuid4().hex
        self.password = hash_password(password, self.salt)

    def verify_password(self, password: str) -> bool:
        """Verify password against stored hash"""
        return self.password == hash_password(password, self.salt)

    def generate_token(self) -> str:
        """Generate a new token for the user"""
        self.token = uuid.uuid4().hex
        self.expireAt = utc_now_no_microseconds() + timedelta(hours=24)
        return self.token

    def is_token_valid(self) -> bool:
        """Check if token is still valid"""
        if not self.token or not self.expireAt:
            return False
        return utc_now_no_microseconds() < self.expireAt

    def to_dict(self) -> dict:
        """Convert user to dictionary (for GET /users/me)"""
        return {
            "id": str(self.id),
            "username": self.username,
            "email": self.email,
            "fullName": self.fullName,
            "dni": self.dni,
            "phoneNumber": self.phoneNumber,
            "status": self.status,
        }

    def to_created_response(self) -> dict:
        """Convert user to dictionary (for POST /users)"""
        return {
            "id": str(self.id),
            "createdAt": to_iso_utc(self.createdAt),
        }

    def to_auth_response(self) -> dict:
        """Convert user to dictionary (for POST /users/auth)"""
        return {
            "id": str(self.id),
            "token": self.token,
            "expireAt": to_iso_utc(self.expireAt),
        }
