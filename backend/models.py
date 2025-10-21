# backend/models.py
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base
from sqlalchemy import Column, Integer, String, DateTime, Float, Index

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
class Candle(Base):
    __tablename__ = "candles"

    # We use a composite primary key for uniqueness
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    asset = Column(String, primary_key=True, index=True)
    granularity = Column(String, primary_key=True)

    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    
    # This explicit index is what TimescaleDB will use
    __table_args__ = (
        Index('idx_candles_asset_timestamp', "asset", "timestamp"),
    )