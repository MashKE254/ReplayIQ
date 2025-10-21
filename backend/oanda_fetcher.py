# backend/oanda_fetcher.py
import os
from dotenv import load_dotenv  # <-- ADD THIS

load_dotenv()  # <-- AND ADD THIS

import httpx
from datetime import datetime, timedelta

# OANDA's practice environment API URL
OANDA_API_URL = "https://api-fxpractice.oanda.com/v3"

def get_oanda_candles(instrument: str, granularity: str, count: int = 500):
    """
    Fetches historical candle data from OANDA.
    """
    api_key = os.getenv("OANDA_API_KEY")
    if not api_key:
        raise ValueError("OANDA_API_KEY not set in .env file")

    headers = {
        "Authorization": f"Bearer {api_key}"
    }
    
    params = {
        "granularity": granularity, # e.g., "M1" for 1-minute
        "count": count,
    }

    url = f"{OANDA_API_URL}/instruments/{instrument}/candles"

    try:
        with httpx.Client() as client:
            response = client.get(url, headers=headers, params=params)
            response.raise_for_status()  # Raises an exception for 4xx or 5xx status
            
            data = response.json()
            return data.get("candles", [])
            
    except httpx.HTTPStatusError as e:
        print(f"HTTP error occurred: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
    
    return []

if __name__ == "__main__":
    # A simple test to see if it works
    # Run this file directly: python oanda_fetcher.py
    print("Testing OANDA connection...")
    candles = get_oanda_candles("EUR_USD", "M1", count=5)
    if candles:
        print(f"Successfully fetched {len(candles)} candles.")
        print(f"Last candle: {candles[-1]}")
    else:
        print("Failed to fetch candles. Check API key and instrument name.")