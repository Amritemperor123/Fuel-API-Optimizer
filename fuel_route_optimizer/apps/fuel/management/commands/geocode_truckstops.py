import time
from django.core.management.base import BaseCommand
from django.contrib.gis.geos import Point
from apps.fuel.models import TruckStop
from services.geocoder_service import GeocoderService

class Command(BaseCommand):
    help = 'Pre-geocodes truck stops that do not have coordinates yet.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--batch-size', type=int, default=0,
            help='Max number of stops to geocode (0 = all)'
        )

    def handle(self, *args, **kwargs):
        batch_size = kwargs['batch_size']
        stops = TruckStop.objects.filter(location__isnull=True)
        count = stops.count()
        
        if batch_size > 0:
            stops = stops[:batch_size]
            self.stdout.write(self.style.WARNING(
                f"Found {count} truck stops without coordinates. Geocoding first {batch_size}..."
            ))
        else:
            self.stdout.write(self.style.WARNING(
                f"Found {count} truck stops without coordinates. Starting geocoding..."
            ))
        
        # Cache city+state geocodes to avoid duplicate API calls
        city_state_cache = {}
        success = 0
        failed = 0
        cached_hits = 0
        
        for stop in stops:
            city_state_key = f"{stop.city}, {stop.state}"
            
            # Check our local city+state cache first
            if city_state_key in city_state_cache:
                coords = city_state_cache[city_state_key]
                cached_hits += 1
            else:
                # Try full address first
                full_address = f"{stop.address}, {stop.city}, {stop.state}, USA"
                coords = GeocoderService.geocode_address(full_address)
                
                if not coords:
                    # Fallback to city + state
                    coords = GeocoderService.geocode_address(f"{stop.city}, {stop.state}, USA")
                
                if coords:
                    city_state_cache[city_state_key] = coords
                
                # Respect Nominatim rate limit (only when we actually hit the API)
                time.sleep(1)
            
            if coords:
                stop.longitude, stop.latitude = coords
                stop.location = Point(coords[0], coords[1], srid=4326)
                stop.save()
                success += 1
            else:
                failed += 1
                self.stdout.write(self.style.ERROR(
                    f"Failed to geocode: {stop.truckstop_name} ({stop.city}, {stop.state})"
                ))
            
            if (success + failed) % 100 == 0:
                self.stdout.write(f"Progress: {success + failed} processed, {success} success, {failed} failed, {cached_hits} cache hits")
            
        self.stdout.write(self.style.SUCCESS(
            f"Geocoding complete. Success: {success}, Failed: {failed}, Cache hits: {cached_hits}"
        ))
