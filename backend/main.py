# backend/main.py
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta
from typing import List

# --- ADD THIS IMPORT ---
from fastapi.middleware.cors import CORSMiddleware

import models, schemas  # We updated this import in a previous step
from database import SessionLocal, engine
from oanda_fetcher import get_oanda_candles  # IMPORT OANDA FETCHER
from models import Candle  # IMPORT CANDLE MODEL

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- ADD THIS ENTIRE BLOCK ---
# This is the CORS configuration
origins = [
    "http://localhost:5173", # Your React frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # Allow all methods (GET, POST, etc.)
    allow_headers=["*"], # Allow all headers
)
# --- END OF NEW BLOCK ---


# Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Endpoint 1: User Signup (Already Exists) ---
@app.post("/users/", response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Creates a new user in the database.
    """
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # In a real app, you would hash the password here!
    # For now, we'll store it as plain text for simplicity.
    hashed_password = user.password + "notreallyhashed" 
    
    new_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


# --- Endpoint 2: Ingest Market Data (NEW) ---
@app.post("/ingest-data/", response_model=schemas.IngestResponse)
def ingest_market_data(request: schemas.IngestRequest, db: Session = Depends(get_db)):
    """
    Fetches candle data from OANDA and ingests it into the TimescaleDB.
    """
    # 1. Fetch data from OANDA
    # OANDA uses "_" for assets, e.g., "EUR_USD"
    oanda_asset_name = request.asset.replace("/", "_").upper()
    
    raw_candles = get_oanda_candles(
        instrument=oanda_asset_name,
        granularity=request.granularity,
        count=request.count
    )
    
    if not raw_candles:
        raise HTTPException(status_code=404, detail="No candles fetched from OANDA. Check asset/granularity.")

    ingested_count = 0
    
    # 2. Parse and save to DB
    for c in raw_candles:
        if not c.get('complete', False):
            continue # Skip incomplete candles

        try:
            candle_time = datetime.fromisoformat(c['time'].replace('Z', '+00:00'))
            
            new_candle = Candle(
                timestamp=candle_time,
                asset=request.asset, # Store with "/", e.g., "EUR/USD"
                granularity=request.granularity,
                open=float(c['mid']['o']),
                high=float(c['mid']['h']),
                low=float(c['mid']['l']),
                close=float(c['mid']['c']),
                volume=int(c['volume'])
            )
            
            db.add(new_candle)
            db.commit() # Commit one by one
            ingested_count += 1
            
        except IntegrityError:
            # This happens if the candle (timestamp, asset, granularity) already exists
            db.rollback() # Rollback the failed transaction
            continue # Skip this duplicate and continue
        except Exception as e:
            db.rollback()
            print(f"Error processing candle: {e}")
            continue

    return {
        "asset": request.asset,
        "granularity": request.granularity,
        "candles_fetched": len(raw_candles),
        "candles_ingested": ingested_count
    }


# --- Endpoint 3: Serve Market Data (NEW) ---
@app.get("/market-data/", response_model=List[schemas.CandleOut])
def get_market_data(
    asset: str,
    granularity: str,
    start_time: datetime,
    end_time: datetime,
    db: Session = Depends(get_db)
):
    """
    Fetches candle data from our database for the frontend chart.
    """
    candles = db.query(Candle).filter(
        Candle.asset == asset,
        Candle.granularity == granularity,
        Candle.timestamp >= start_time,
        Candle.timestamp <= end_time
    ).order_by(Candle.timestamp.asc()).all()
    
    if not candles:
        # Note: I changed the 4404 typo to 404
        raise HTTPException(status_code=404, detail="No market data found for the specified range.")
        
    return candles