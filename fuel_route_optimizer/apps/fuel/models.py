from django.db import models
from django.contrib.gis.db import models as gis_models

class TruckStop(models.Model):
    opis_id = models.CharField(max_length=100, unique=True)
    truckstop_name = models.CharField(max_length=255)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    rack_id = models.CharField(max_length=100, blank=True, null=True)
    retail_price = models.FloatField()

    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    location = gis_models.PointField(geography=True, null=True, blank=True)

    class Meta:
        indexes = [
            gis_models.Index(fields=['location'], name='truckstop_location_gix'),
        ]

    def __str__(self):
        return f"{self.truckstop_name} - {self.city}, {self.state} (${self.retail_price})"
