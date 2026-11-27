from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.db.models import Q

from apps.warehouse.constants import STORAGE_CAPACITY


class OccupancySnapshot(models.Model):

    snapshot_date = models.DateField(unique=True)

    occupied_count = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(STORAGE_CAPACITY),
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["snapshot_date"]

        constraints = [
            models.CheckConstraint(
                condition=Q(occupied_count__gte=0)
                & Q(occupied_count__lte=STORAGE_CAPACITY),
                name="occupancy_within_warehouse_capacity",
            )
        ]

    @property
    def free_count(self):
        return STORAGE_CAPACITY - self.occupied_count

    def __str__(self):
        return f"{self.snapshot_date}: {self.occupied_count}/24 occupied"