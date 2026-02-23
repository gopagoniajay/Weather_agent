import requests
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

class SeismicClient:
    """
    Client for interacting with USGS Earthquake Hazards Program API.
    """
    
    BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

    def get_recent_earthquakes(self, 
                               min_magnitude: float = 2.5, 
                               lookback_hours: int = 24,
                               min_latitude: Optional[float] = None,
                               max_latitude: Optional[float] = None,
                               min_longitude: Optional[float] = None,
                               max_longitude: Optional[float] = None) -> Dict[str, Any]:
        """
        Fetches recent earthquakes based on criteria.
        
        Args:
            min_magnitude (float): Minimum magnitude to retrieve. Default is 2.5.
            lookback_hours (int): How many hours back to search.
            min_latitude, max_latitude, min_longitude, max_longitude: Bounding box for search.
            
        Returns:
            Dict[str, Any]: JSON response from USGS API (GeoJSON format).
        """
        start_time = (datetime.utcnow() - timedelta(hours=lookback_hours)).isoformat()
        
        params = {
            "format": "geojson",
            "starttime": start_time,
            "minmagnitude": min_magnitude,
            "orderby": "time"
        }
        
        if all(v is not None for v in [min_latitude, max_latitude, min_longitude, max_longitude]):
            params.update({
                "minlatitude": min_latitude,
                "maxlatitude": max_latitude,
                "minlongitude": min_longitude,
                "maxlongitude": max_longitude
            })
            
        try:
            response = requests.get(self.BASE_URL, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching seismic data: {e}")
            return {}

    def check_for_critical_alerts(self, min_magnitude: float = 5.0) -> Dict[str, Any]:
        """
        Quick check for any significant earthquakes (M5.0+) in the last hour.
        """
        return self.get_recent_earthquakes(min_magnitude=min_magnitude, lookback_hours=1)
