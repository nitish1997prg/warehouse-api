
from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework.exceptions import (
    APIException,
    NotFound,
    ValidationError,
)

from .models import Location, Pallet
from apps.dashboard.services import record_daily_occupancy


class WarehouseConflict(APIException):

    status_code = 409
    default_detail = "The warehouse state conflicts with this operation."
    default_code = "warehouse_conflict"


def load_pallet(
    *,
    pallet_number,
    barcode,
    product_name,
    quantity,
    destination_location,
):
    """
    Load a pallet into an available storage location.

    The operation is atomic. Database constraints protect
    the final placement even if concurrent requests occur.
    """

    try:
        with transaction.atomic():

            location = Location.objects.select_for_update().get(
                code=destination_location
            )

            if location.is_transfer:
                raise ValidationError({
                    "destination_location":
                        "A1 cannot be used for storage."
                })

            # Authoritative occupancy check.
            occupied = Pallet.objects.filter(
                location=location,
                status=Pallet.Status.ACTIVE,
            ).exists()

            if occupied:
                raise WarehouseConflict({
                    "destination_location":
                        f"{location.code} is already occupied."
                })

            # Additional duplicate checks.
            if Pallet.objects.filter(
                pallet_number=pallet_number
            ).exists():
                raise WarehouseConflict({
                    "pallet_number":
                        "This pallet number has already been used."
                })

            if Pallet.objects.filter(
                barcode=barcode
            ).exists():
                raise WarehouseConflict({
                    "barcode":
                        "This barcode has already been used."
                })

            pallet = Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                product_name=product_name,
                quantity=quantity,
                location=location,
                status=Pallet.Status.ACTIVE,
            )

            record_daily_occupancy()

            return pallet

    except Location.DoesNotExist:
        raise ValidationError({
            "destination_location":
                "The specified location does not exist."
        })

    except IntegrityError:
        # The atomic block has rolled back at this point.
        # Inspect the state and return a useful conflict.
        if Pallet.objects.filter(
            pallet_number=pallet_number
        ).exists():
            raise WarehouseConflict({
                "pallet_number":
                    "This pallet number has already been used."
            })

        if Pallet.objects.filter(
            barcode=barcode
        ).exists():
            raise WarehouseConflict({
                "barcode":
                    "This barcode has already been used."
            })

        raise WarehouseConflict(
            "The destination may have been occupied by another "
            "operation. Refresh the warehouse map and retry."
        )


def unload_pallet(*, location_code):
    """
    Unload the active pallet at a storage location.

    The pallet record is preserved for historical tracking.
    Its location becomes NULL and its status becomes UNLOADED.
    """

    try:
        with transaction.atomic():

            location = Location.objects.select_for_update().get(
                code=location_code
            )

            if location.is_transfer:
                raise ValidationError({
                    "location":
                        "A1 is a transfer point, not a storage location."
                })

            pallet = Pallet.objects.select_for_update().filter(
                location=location,
                status=Pallet.Status.ACTIVE,
            ).first()

            if pallet is None:
                raise WarehouseConflict({
                    "location":
                        f"No active pallet exists at {location.code}."
                })

            pallet.location = None
            pallet.status = Pallet.Status.UNLOADED
            pallet.unloaded_at = timezone.now()

            pallet.save(
                update_fields=[
                    "location",
                    "status",
                    "unloaded_at",
                    "updated_at",
                ]
            )

            record_daily_occupancy()

            return pallet

    except Location.DoesNotExist:
        raise NotFound(
            f"Warehouse location {location_code} does not exist."
        )
