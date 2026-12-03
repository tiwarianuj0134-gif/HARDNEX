import uuid
from sqlalchemy import Column, Float, Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID

from app.db import Base


class Telemetry(Base):
    __tablename__ = "telemetry"

    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_id     = Column(UUID(as_uuid=True), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    node_type     = Column(String(20))
    temperature   = Column(Float)
    humidity      = Column(Float)
    pressure      = Column(Float)
    vibration_x   = Column(Float)
    vibration_y   = Column(Float)
    vibration_z   = Column(Float)
    gyro_x        = Column(Float)
    gyro_y        = Column(Float)
    gyro_z        = Column(Float)
    bus_voltage   = Column(Float)
    current_ma    = Column(Float)
    power_mw      = Column(Float)
    ir_temperature = Column(Float)
    distance_mm   = Column(Float)
    gas_level     = Column(Float)
    gas_alert     = Column(Boolean, default=False)
    shaft_angle   = Column(Float)
    shaft_rpm     = Column(Float)
    sound_level   = Column(Float)
    light_level   = Column(Float)
    contact_temp  = Column(Float)
    moisture_level = Column(Float)
    water_detected = Column(Boolean, default=False)
    fft_peak_hz   = Column(Float)
    vib_magnitude = Column(Float)
    anomaly_score = Column(Float)
    is_anomaly    = Column(Boolean, default=False)
    recorded_at   = Column(DateTime(timezone=True), server_default=func.now())
