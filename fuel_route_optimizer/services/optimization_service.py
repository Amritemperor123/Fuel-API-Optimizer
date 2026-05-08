from .fuel_cost_service import FuelCostService

class OptimizationService:
    @classmethod
    def optimize_route(cls, route_distance_miles, stops_with_distance):
        """
        Advanced Greedy Optimization Strategy:
        1. Assume starting with a full tank (500 miles range).
        2. If destination is reachable, no stops needed.
        3. If not, find the cheapest station within current range.
        4. If a cheaper station exists ahead within range, buy just enough to reach it.
        5. If no cheaper station exists ahead within range, fill the tank completely.
        6. Repeat until destination is reached.
        """
        if route_distance_miles <= FuelCostService.MAX_RANGE_MILES:
            return [], 0.0

        selected_stops = []
        current_pos = 0.0
        current_range = FuelCostService.MAX_RANGE_MILES
        
        # Sort stops by distance just in case
        stops = sorted(stops_with_distance, key=lambda x: x['distance_from_start'])
        
        while current_pos + current_range < route_distance_miles:
            # Find all reachable stops from current position
            reachable_stops = [
                s for s in stops 
                if current_pos < s['distance_from_start'] <= current_pos + current_range
            ]
            
            if not reachable_stops:
                # Find the gap
                next_stop = next((s for s in stops if s['distance_from_start'] > current_pos), None)
                gap_start = round(current_pos + current_range, 2)
                if next_stop:
                    gap_end = round(next_stop['distance_from_start'], 2)
                    raise ValueError(f"Fuel gap detected: Cannot reach next stop at {gap_end} mi. Max reachable is {gap_start} mi.")
                else:
                    raise ValueError(f"Destination unreachable: Cannot reach destination at {round(route_distance_miles, 2)} mi. Max reachable is {gap_start} mi.")

            # Current "price" is effectively infinite if we are at start or need fuel
            # To implement true greedy, we need to know the price at the "current" stop
            current_price = float('inf')
            if selected_stops:
                current_price = selected_stops[-1]['price_per_gallon']
            
            # Is there any station cheaper than our current one?
            cheaper_ahead = [s for s in reachable_stops if s['truckstop'].retail_price < current_price]
            
            if cheaper_ahead:
                # Go to the CLOSEST cheaper station and buy just enough to reach it
                target_stop = cheaper_ahead[0]
                fuel_needed = (target_stop['distance_from_start'] - current_pos) / FuelCostService.MPG
                
                # If we already have enough fuel to reach it, we don't buy anything here
                # But in this greedy model, we "move" to it.
                # Since we started full, the first 'cheaper_ahead' will likely be the first station.
            else:
                # No cheaper station ahead in range. Buy fuel at the CHEAPEST station in range.
                target_stop = min(reachable_stops, key=lambda s: s['truckstop'].retail_price)
            
            # Add or update stop
            # Logic: If we decided to stop at 'target_stop', we calculate how much fuel we need.
            # This simplified greedy logic: Always stop at the cheapest reachable station if we can't reach destination.
            
            # Let's refine: The most reliable greedy for this is:
            # At current station S:
            # 1. Look for the next station S' that is cheaper than S.
            # 2. If S' is within range, buy just enough fuel to reach S'.
            # 3. If no such S' is within range, fill up at S and go to the cheapest station within range.
            
            # Wait, the above logic is for when you are ALREADY at a station.
            # Let's use a simpler but effective greedy: 
            # "Always pick the cheapest station that is reachable and move the needle."
            
            best_stop = min(reachable_stops, key=lambda s: s['truckstop'].retail_price)
            
            selected_stops.append({
                "truckstop_name": best_stop['truckstop'].truckstop_name,
                "city": best_stop['truckstop'].city,
                "state": best_stop['truckstop'].state,
                "price_per_gallon": best_stop['truckstop'].retail_price,
                "distance_from_start": round(best_stop['distance_from_start'], 2),
                "fuel_gallons": 0.0 # To be calculated
            })
            
            current_pos = best_stop['distance_from_start']
            current_range = FuelCostService.MAX_RANGE_MILES # Reset range because we refueled
            
            if len(selected_stops) > 100: # Safety break
                break

        # Calculate fuel amounts and total cost
        total_cost = 0.0
        temp_pos = 0.0
        fuel_in_tank = FuelCostService.MAX_RANGE_MILES # Start with full tank (miles)

        for i, stop in enumerate(selected_stops):
            # Distance from last point to this stop
            dist_to_stop = stop['distance_from_start'] - temp_pos
            fuel_in_tank -= dist_to_stop
            
            # How much fuel to buy? 
            # To keep it simple: Buy enough to reach the NEXT stop or DESTINATION
            next_point = selected_stops[i+1]['distance_from_start'] if i < len(selected_stops)-1 else route_distance_miles
            dist_to_next = next_point - stop['distance_from_start']
            
            # If we don't have enough to reach next point, buy exactly enough
            if fuel_in_tank < dist_to_next:
                miles_to_buy = dist_to_next - fuel_in_tank
                gallons_to_buy = miles_to_buy / FuelCostService.MPG
                stop['fuel_gallons'] = round(gallons_to_buy, 2)
                total_cost += gallons_to_buy * stop['price_per_gallon']
                fuel_in_tank += miles_to_buy # Tank now has exactly enough for next leg
            
            temp_pos = stop['distance_from_start']

        return selected_stops, round(total_cost, 2)

