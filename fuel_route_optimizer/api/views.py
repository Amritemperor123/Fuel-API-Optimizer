from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

from .serializers import OptimizeRouteRequestSerializer, OptimizeRouteResponseSerializer
from services.geocoder_service import GeocoderService
from services.osrm_service import OSRMService
from services.corridor_service import CorridorService
from services.optimization_service import OptimizationService

import logging

logger = logging.getLogger(__name__)

class OptimizeRouteView(APIView):
    def post(self, request):
        serializer = OptimizeRouteRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
        start_address = serializer.validated_data['start']
        dest_address = serializer.validated_data['destination']
        
        # Checking overall cache
        cache_key = f"route:{start_address}:{dest_address}".replace(' ', '_').lower()
        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response)
            
        try:
            # 1. Geocode
            start_coords = GeocoderService.geocode_address(start_address)
            dest_coords = GeocoderService.geocode_address(dest_address)
            
            if not start_coords or not dest_coords:
                return Response({"error": "Invalid start or destination location"}, status=status.HTTP_400_BAD_REQUEST)
                
            # 2. Get Route
            route_data = OSRMService.get_route(start_coords, dest_coords)
            
            if not route_data or 'geometry' not in route_data:
                return Response({"error": "No valid route found"}, status=status.HTTP_400_BAD_REQUEST)
                
            # 3. Get Corridor Stops
            stops_with_distance = CorridorService.get_truck_stops_along_route(
                route_data['geometry'], 
                route_data['distance_miles']
            )
            
            # 4. Optimize
            selected_stops, total_cost = OptimizationService.optimize_route(
                route_data['distance_miles'], 
                stops_with_distance
            )
            
            response_data = {
                "distance_miles": round(route_data['distance_miles'], 2),
                "estimated_total_fuel_cost": total_cost,
                "estimated_duration_hours": round(route_data['duration_hours'], 2),
                "fuel_stops": selected_stops,
                "route_geometry": route_data['geometry']
            }
            
            # Validate output structure
            response_serializer = OptimizeRouteResponseSerializer(data=response_data)
            response_serializer.is_valid(raise_exception=True)
            
            cache.set(cache_key, response_serializer.data, timeout=60*60*24)
            
            return Response(response_serializer.data)
            
        except ValueError as ve:
            logger.error(f"Validation Error: {str(ve)}")
            return Response({"error": str(ve)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.exception("Unexpected Server Error")
            return Response({"error": "An unexpected error occurred on the server."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
