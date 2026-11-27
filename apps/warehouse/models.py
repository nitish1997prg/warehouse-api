
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
    RegexValidator,
)
from django.db import models
from django.db.models import Q

from .constants import (
    STORAGE_CAPACITY,
    TRANSFER_LOCATION_CODE,
)


class Location(models.Model):

    code = models.CharField(
        max_length=2,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[A-E][1-5]$",
                message="Location must be between A1 and E5."
            )
        ]
    )

    is_transfer = models.BooleanField(default=False)

    class Meta:
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(code=TRANSFER_LOCATION_CODE, is_transfer=True)
                    | (
                        ~Q(code=TRANSFER_LOCATION_CODE)
                        & Q(is_transfer=False)
                    )
                ),
                name="only_a1_is_transfer_location",
            )
        ]

    def clean(self):
        super().clean()

        expected_transfer = self.code == TRANSFER_LOCATION_CODE

        if self.is_transfer != expected_transfer:
            raise ValidationError(
                "A1 must be the transfer point; "
                "all other locations must be storage locations."
            )

    def __str__(self):
        return self.code


class Pallet(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        UNLOADED = "UNLOADED", "Unloaded"

    pallet_number = models.CharField(
        max_length=50,
        unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    product_name = models.CharField(max_length=150)

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="pallets",
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    unloaded_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["pallet_number"]

        constraints = [
            models.UniqueConstraint(
                fields=["location"],
                name="one_pallet_per_location",
            ),

            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="pallet_quantity_must_be_positive",
            ),

            models.CheckConstraint(
                condition=(
                    Q(
                        status="ACTIVE",
                        location__isnull=False
                    )
                    |
                    Q(
                        status="UNLOADED",
                        location__isnull=True
                    )
                ),
                name="pallet_status_matches_location",
            ),
        ]

    def clean(self):
        super().clean()

        if self.location and self.location.is_transfer:
            raise ValidationError({
                "location": "Pallets cannot occupy transfer point A1."
            })

        if self.status == self.Status.ACTIVE and not self.location:
            raise ValidationError({
                "location": "An active pallet must have a storage location."
            })

        if self.status == self.Status.UNLOADED and self.location:
            raise ValidationError({
                "location": "An unloaded pallet cannot occupy a location."
            })

    def __str__(self):
        return self.pallet_number


class Shuttle(models.Model):

    class Status(models.TextChoices):
        IDLE = "IDLE", "Idle"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        OFFLINE = "OFFLINE", "Offline"

    identifier = models.CharField(
        max_length=50,
        unique=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDLE
    )

    battery_percentage = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(battery_percentage__gte=0)
                & Q(battery_percentage__lte=100),
                name="shuttle_battery_between_0_and_100",
            )
        ]

    def __str__(self):
        return self.identifier
