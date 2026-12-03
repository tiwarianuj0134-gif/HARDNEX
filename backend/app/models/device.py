import uuid
from sqlalchemy import Column, ForeignKey, String, DateTime, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID

from app.db import Base


class Device(Base):
    __tablename__ = "devices"

    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name       = Column(String(100), nullable=False)
    location   = Column(String(100))
    type       = Column(String(50))
    api_key    = Column(String(255), unique=True, nullable=False)
    status            = Column(String(20), default="offline")
    firmware_version  = Column(String(50))
    last_seen  = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    owner_id   = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    tags       = Column(ARRAY(String), server_default="{}", nullable=False)
