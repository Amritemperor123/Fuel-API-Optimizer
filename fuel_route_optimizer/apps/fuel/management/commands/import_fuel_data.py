import csv
from django.core.management.base import BaseCommand
from apps.fuel.models import TruckStop

class Command(BaseCommand):
    help = 'Imports fuel data from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        csv_file_path = kwargs['csv_file']
        
        try:
            with open(csv_file_path, mode='r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                truckstops_to_create = []
                truckstops_to_update = []
                
                existing_opis_ids = set(TruckStop.objects.values_list('opis_id', flat=True))
                
                for row in reader:
                    # Validate columns
                    try:
                        opis_id = row['OPIS Truckstop ID']
                        name = row['Truckstop Name']
                        address = row['Address']
                        city = row['City']
                        state = row['State']
                        rack_id = row['Rack ID']
                        retail_price = float(row['Retail Price'])
                    except (KeyError, ValueError) as e:
                        self.stdout.write(self.style.WARNING(f"Skipping row due to error: {str(e)}. Row: {row}"))
                        continue
                        
                    if opis_id in existing_opis_ids:
                        # Could add to truckstops_to_update but ignoring duplicates for now
                        continue
                        
                    truckstop = TruckStop(
                        opis_id=opis_id,
                        truckstop_name=name,
                        address=address,
                        city=city,
                        state=state,
                        rack_id=rack_id,
                        retail_price=retail_price
                    )
                    truckstops_to_create.append(truckstop)
                    existing_opis_ids.add(opis_id)
                
                # Bulk create
                if truckstops_to_create:
                    TruckStop.objects.bulk_create(truckstops_to_create, batch_size=500)
                    self.stdout.write(self.style.SUCCESS(f"Successfully imported {len(truckstops_to_create)} truck stops."))
                else:
                    self.stdout.write(self.style.SUCCESS("No new truck stops to import."))
                    
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"File {csv_file_path} not found."))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error importing fuel data: {str(e)}"))
