from django.contrib.gis.geos import LineString, Point
from django.contrib.gis.measure import D
from apps.fuel.models import TruckStop
from shapely.geometry import shape, Point as ShapelyPoint

class CorridorService:
    @classmethod
    def get_truck_stops_along_route(cls, geojson_geometry, route_distance_miles, max_distance_miles=10):
        """
        Given a route geometry (GeoJSON LineString) and total route distance in miles,
        find all truck stops within max_distance_miles of the route.
        Returns a list of dicts with truckstop data and projected distance from start.
        """
        # Create GEOS LineString from GeoJSON coordinates for PostGIS query
        coords = geojson_geometry['coordinates']
        route_line = LineString(coords)
        
        # Query truck stops within the corridor
        stops_qs = TruckStop.objects.filter(
            location__distance_lte=(route_line, D(mi=max_distance_miles))
        )
        
        # Use shapely to project points onto the line to find distance from start
        shapely_line = shape(geojson_geometry)
        
        stops_with_distance = []
        for stop in stops_qs:
            if not stop.longitude or not stop.latitude:
                continue
            
            stop_point = ShapelyPoint(stop.longitude, stop.latitude)
            # project returns distance along the line normalized to [0, 1]
            projected_fraction = shapely_line.project(stop_point, normalized=True)
            distance_from_start = projected_fraction * route_distance_miles
            
            stops_with_distance.append({
                "truckstop": stop,
                "distance_from_start": distance_from_start
            })
            
        # Sort stops by distance from start
        stops_with_distance.sort(key=lambda x: x['distance_from_start'])
        
        return stops_with_distance
