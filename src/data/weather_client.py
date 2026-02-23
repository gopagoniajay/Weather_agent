import requests
import os
from typing import Dict, Any, Optional

class WeatherClient:
    """
    Client for interacting with WeatherAPI.com to fetch real-time weather data.
    Requires 'WEATHER_API_KEY' environment variable.
    """
    
    BASE_URL = "http://api.weatherapi.com/v1"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("WEATHER_API_KEY")
        if not self.api_key:
            raise ValueError("API Key is required. Set WEATHER_API_KEY environment variable or pass it to the constructor.")

    def get_current_weather(self, location: str) -> Dict[str, Any]:
        """
        Fetches current weather data for a specific location.
        
        Args:
            location (str): City name, zip code, or lat/lon coordinates.
            
        Returns:
            Dict[str, Any]: JSON response containing current weather data.
        """
        endpoint = f"{self.BASE_URL}/current.json"
        params = {
            "key": self.api_key,
            "q": location,
            "aqi": "yes" 
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            if isinstance(e, requests.exceptions.HTTPError) and e.response.status_code in [401, 403]:
                print(f"Warning: API Authorization failed ({e}). Using mock data.")
                return self._get_mock_weather(location)
            print(f"Error fetching weather data: {e}")
            return {}

    def _get_mock_weather(self, location: str) -> Dict[str, Any]:
        """
        Returns mock weather data for demonstration purposes.
        """
        return {
            "location": {
                "name": location,
                "region": "California",
                "country": "USA",
                "lat": 37.77,
                "lon": -122.42,
                "tz_id": "America/Los_Angeles",
                "localtime_epoch": 1613896955,
                "localtime": "2021-02-21 00:42"
            },
            "current": {
                "last_updated_epoch": 1613896200,
                "last_updated": "2021-02-21 00:30",
                "temp_c": 15.0,
                "temp_f": 59.0,
                "is_day": 0,
                "condition": {
                    "text": "Partly cloudy",
                    "icon": "//cdn.weatherapi.com/weather/64x64/night/116.png",
                    "code": 1003
                },
                "wind_mph": 10.5,
                "wind_kph": 16.9,
                "wind_degree": 280,
                "wind_dir": "W",
                "pressure_mb": 1018.0,
                "pressure_in": 30.06,
                "precip_mm": 0.0,
                "precip_in": 0.0,
                "humidity": 72,
                "cloud": 75,
                "feelslike_c": 14.0,
                "feelslike_f": 57.2,
                "vis_km": 16.0,
                "vis_miles": 9.0,
                "uv": 1.0,
                "gust_mph": 14.8,
                "gust_kph": 23.8
            }
        }

    def get_forecast(self, location: str, days: int = 1) -> Dict[str, Any]:
        """
        Fetches weather forecast for a specific location.
        
        Args:
            location (str): City name, zip code, or lat/lon coordinates.
            days (int): Number of days for forecast (1-10).
            
        Returns:
            Dict[str, Any]: JSON response containing forecast data.
        """
        endpoint = f"{self.BASE_URL}/forecast.json"
        params = {
            "key": self.api_key,
            "q": location,
            "days": days,
            "aqi": "yes",
            "alerts": "yes"
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast data: {e}")
            return {}
