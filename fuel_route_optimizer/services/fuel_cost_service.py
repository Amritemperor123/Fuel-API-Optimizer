class FuelCostService:
    MPG = 10.0
    MAX_RANGE_MILES = 500.0
    MAX_CAPACITY_GALLONS = 50.0

    @classmethod
    def calculate_fuel_needed(cls, distance_miles):
        return distance_miles / cls.MPG

    @classmethod
    def calculate_cost(cls, gallons, price_per_gallon):
        return round(gallons * price_per_gallon, 2)
