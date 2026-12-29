import os
from datetime import datetime
import requests

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


# ==================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==================================

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not OPENWEATHER_API_KEY:
    raise ValueError("OPENWEATHER_API_KEY is missing in .env")


# ==================================
# 2. CREATE FASTAPI APPLICATION
# ==================================

app = FastAPI(
    title="Weather & Tools API",
    description="FastAPI endpoints used as tools by the Gemini AI agent in mains.py",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this in production
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================
# 3. ROOT & HEALTH ENDPOINTS
# ==================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Weather & Tools FastAPI Server",
        "status": "Running",
        "endpoints": ["/datetime", "/add?a=2&b=3", "/weather?city=London", "/health"],
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Weather & Tools API"
    }


# ==================================
# 4. TOOL ENDPOINTS
# ==================================

@app.get("/datetime")
def get_current_datetime() -> dict[str, str]:
    """To get the current date and time"""
    return {"datetime": datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")}


@app.get("/add")
def add_numbers(
    a: int = Query(..., description="First number"),
    b: int = Query(..., description="Second number")
) -> dict[str, int]:
    """To perform two numbers addition"""
    return {"result": a + b}


@app.get("/weather")
def get_weather(city: str = Query(..., description="City name")):
    """Get current weather information for a given city."""
    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"City '{city}' not found.")

        response.raise_for_status()
        data = response.json()

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": f'{data["main"]["temp"]} °C',
            "feels_like": f'{data["main"]["feels_like"]} °C',
            "humidity": f'{data["main"]["humidity"]}%',
            "weather": data["weather"][0]["description"],
            "wind_speed": f'{data["wind"]["speed"]} m/s'
        }

    except HTTPException:
        raise
    except requests.exceptions.RequestException as e:
        safe_error = str(e).replace(OPENWEATHER_API_KEY, "***")
        raise HTTPException(status_code=502, detail=f"Weather API error: {safe_error}")


# ==================================
# 5. RUN SERVER
# ==================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=False)
