import requests
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)

class GeocoderService:
    BASE_URL = "https://nominatim.openstreetmap.org/search"
    HEADERS = {
        "User-Agent": "FuelRouteOptimizer/1.0"
    }

    @classmethod
    def geocode_address(cls, address):
        """
        Geocodes a string address to (longitude, latitude).
        Uses Redis cache to minimize API calls.
        """
        cache_key = f"geocode:{address.lower().replace(' ', '_')}"
        cached_coords = cache.get(cache_key)
        
        if cached_coords:
            return cached_coords
            
        params = {
            "q": address,
            "format": "json",
            "limit": 1
        }
        
        try:
            response = requests.get(cls.BASE_URL, params=params, headers=cls.HEADERS, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                return None
                
            lat = float(data[0]['lat'])
            lon = float(data[0]['lon'])
            
            coords = (lon, lat)
            # Cache for 30 days
            cache.set(cache_key, coords, timeout=60*60*24*30)
            
            return coords
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Geocoding error for {address}: {str(e)}")
            return None
