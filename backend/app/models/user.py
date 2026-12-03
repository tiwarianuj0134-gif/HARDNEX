import uuid
from sqlalchemy import BigInteger, Boolean, Column, JSON, String, DateTime, Integer, func
from sqlalchemy.dialects.postgresql import UUID

from app.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100))
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=True)
    role = Column(String(20), default="viewer")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True))
    failed_login_attempts = Column(Integer, nullable=False, default=0, server_default="0")
    locked_until = Column(DateTime(timezone=True), nullable=True)
    oauth_provider = Column(String(50), nullable=True)
    oauth_id       = Column(String(200), nullable=True)
    phone_number = Column(String(30), nullable=True)
    totp_secret  = Column(String(64), nullable=True)
    totp_enabled = Column(Boolean, nullable=False, default=False, server_default="false")
    totp_last_step = Column(BigInteger, nullable=True)
    token_version = Column(Integer, nullable=False, default=0, server_default="0")
    permissions = Column(JSON, nullable=True)
