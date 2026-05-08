from rest_framework import serializers

class OptimizeRouteRequestSerializer(serializers.Serializer):
    start = serializers.CharField(max_length=255)
    destination = serializers.CharField(max_length=255)

class FuelStopSerializer(serializers.Serializer):
    truckstop_name = serializers.CharField()
    city = serializers.CharField()
    state = serializers.CharField()
    price_per_gallon = serializers.FloatField()
    distance_from_start = serializers.FloatField()
    fuel_gallons = serializers.FloatField()

class OptimizeRouteResponseSerializer(serializers.Serializer):
    distance_miles = serializers.FloatField()
    estimated_total_fuel_cost = serializers.FloatField()
    estimated_duration_hours = serializers.FloatField()
    fuel_stops = FuelStopSerializer(many=True)
    route_geometry = serializers.DictField()
