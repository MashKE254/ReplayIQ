# backend/schemas.py
from pydantic import BaseModel, EmailStr
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    class Config:
        orm_mode = True
        
class CandleOut(BaseModel):
    """
    Schema for returning candle data to the frontend.
    """
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
    class Config:
        orm_mode = True # Lets Pydantic read data directly from the model

class IngestRequest(BaseModel):
    """
    Schema for the data ingestion request.
    """
    asset: str
    granularity: str
    count: int = 500

class IngestResponse(BaseModel):
    """
    Schema for the ingestion response.
    """
    asset: str
    granularity: str
    candles_fetched: int
    candles_ingested: int