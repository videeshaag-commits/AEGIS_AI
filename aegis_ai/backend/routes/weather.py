from fastapi import APIRouter
import requests
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()
from services.weather_service import get_weather
from services.gemini_service import ask_ai

weather = get_weather("Mysore")

prompt = f"""
Weather Data:
{weather}

Give farming advice based on this weather.
"""

ai_response = ask_ai(prompt)
API_KEY = os.getenv("WEATHER_API_KEY")

@router.get("/")
def get_weather():

    weather = get_weather("Mysore")

    url = f"http://api.weatherapi.com/v1/current.json?key={API_KEY}&q={city}"

    response = requests.get(url)

    data = response.json()

    return {
        "temperature": data["current"]["temp_c"],
        "humidity": data["current"]["humidity"],
        "wind_speed": data["current"]["wind_kph"],
        "condition": data["current"]["condition"]["text"],
        "location": data["location"]["name"]
    }