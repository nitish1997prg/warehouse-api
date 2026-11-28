from django.utils import timezone

from apps.warehouse.constants import STORAGE_CAPACITY
from apps.warehouse.models import Pallet

from .models import OccupancySnapshot


def record_daily_occupancy():
    """
    Record the latest known warehouse occupancy for today.

    Called after every successful load/unload operation.
    """

    occupied_count = (
        Pallet.objects.filter(
            status=Pallet.Status.ACTIVE,
            location__isnull=False,
            location__is_transfer=False,
        )
        .values("location_id")
        .distinct()
        .count()
    )

    if occupied_count > STORAGE_CAPACITY:
        raise ValueError("Warehouse capacity exceeded.")

    snapshot, created = OccupancySnapshot.objects.update_or_create(
        snapshot_date=timezone.localdate(),
        defaults={
            "occupied_count": occupied_count,
        },
    )

    return snapshot