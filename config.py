"""
Configuration for Weatherstack API tests
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class Config:
    # Base
    BASE_URL = "https://api.weatherstack.com"
    ACCESS_KEY = os.getenv("WEATHERSTACK_KEY", "your-weatherstack-key-here")

    # Endpoints
    ENDPOINTS = {
        "current": "/current",
        "historical": "/historical",
        "forecast": "/forecast",
        "marine": "/marine",
        "past_marine": "/past-marine",
        "autocomplete": "/autocomplete",
    }

    # Common test parameters
    DEFAULT_QUERY_CITY = "New York"
    DEFAULT_QUERY_CITY_ALT = "London"
    DEFAULT_LAT = "51.517"
    DEFAULT_LON = "-0.106"

    # Date samples (adjust as needed)
    HISTORICAL_DATE = "2019-09-07"
    HISTORICAL_DATE_START = "2019-09-01"
    HISTORICAL_DATE_END = "2019-09-10"

    # Networking
    TIMEOUT = 30
    MAX_RETRIES = 2
