import requests
import logging

logger = logging.getLogger(__name__)

class OSRMService:
    BASE_URL = "http://router.project-osrm.org/route/v1/driving"

    @classmethod
    def get_route(cls, start_coords, end_coords):
        """
        start_coords: tuple of (longitude, latitude)
        end_coords: tuple of (longitude, latitude)
        Returns: distance_miles, duration_hours, geometry
        """
        # OSRM expects coordinates in lon,lat order
        coords = f"{start_coords[0]},{start_coords[1]};{end_coords[0]},{end_coords[1]}"
        url = f"{cls.BASE_URL}/{coords}?overview=full&geometries=geojson"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') != 'Ok' or not data.get('routes'):
                raise ValueError("No route found from OSRM")
                
            route = data['routes'][0]
            
            # OSRM returns distance in meters, duration in seconds
            distance_meters = route['distance']
            duration_seconds = route['duration']
            
            distance_miles = distance_meters * 0.000621371
            duration_hours = duration_seconds / 3600.0
            
            geometry = route['geometry']
            
            return {
                "distance_miles": distance_miles,
                "duration_hours": duration_hours,
                "geometry": geometry
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching route from OSRM: {str(e)}")
            raise
