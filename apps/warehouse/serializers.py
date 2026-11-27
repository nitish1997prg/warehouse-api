
from rest_framework import serializers

from .models import Location, Pallet, Shuttle


class PalletReadSerializer(serializers.ModelSerializer):

    location_code = serializers.CharField(
        source="location.code",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location_code",
            "status",
            "created_at",
            "updated_at",
            "unloaded_at",
        ]


class LocationReadSerializer(serializers.ModelSerializer):

    state = serializers.SerializerMethodField()

    is_occupied = serializers.SerializerMethodField()

    pallet = serializers.SerializerMethodField()

    class Meta:
        model = Location
        fields = [
            "code",
            "is_transfer",
            "state",
            "is_occupied",
            "pallet",
        ]

    def get_active_pallet(self, obj):
        """
        Find the active pallet in this location.

        The view prefetches active pallets to avoid
        unnecessary database queries.
        """

        active_pallets = getattr(
            obj,
            "active_pallets",
            None
        )

        if active_pallets is not None:
            return active_pallets[0] if active_pallets else None

        return obj.pallets.filter(
            status=Pallet.Status.ACTIVE
        ).first()

    def get_state(self, obj):

        if obj.is_transfer:
            return "TRANSFER"

        if self.get_active_pallet(obj):
            return "OCCUPIED"

        return "FREE"

    def get_is_occupied(self, obj):

        if obj.is_transfer:
            return False

        return self.get_active_pallet(obj) is not None

    def get_pallet(self, obj):

        pallet = self.get_active_pallet(obj)

        if pallet is None:
            return None

        return PalletReadSerializer(pallet).data


class ShuttleReadSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle
        fields = [
            "id",
            "identifier",
            "status",
            "battery_percentage",
            "updated_at",
        ]



class PalletLoadSerializer(serializers.Serializer):

    pallet_number = serializers.CharField(
        max_length=50,
        trim_whitespace=True,
    )

    barcode = serializers.CharField(
        max_length=100,
        trim_whitespace=True,
    )

    product_name = serializers.CharField(
        max_length=150,
        trim_whitespace=True,
    )

    quantity = serializers.IntegerField(
        min_value=1,
    )

    destination_location = serializers.CharField(
        max_length=2,
    )

    def validate_pallet_number(self, value):

        if Pallet.objects.filter(
            pallet_number=value
        ).exists():

            raise serializers.ValidationError(
                "This pallet number has already been used."
            )

        return value

    def validate_barcode(self, value):

        if Pallet.objects.filter(
            barcode=value
        ).exists():

            raise serializers.ValidationError(
                "This barcode has already been used."
            )

        return value

    def validate_destination_location(self, value):

        try:
            location = Location.objects.get(code=value)

        except Location.DoesNotExist:

            raise serializers.ValidationError(
                "The specified destination does not exist."
            )

        if location.is_transfer:

            raise serializers.ValidationError(
                "A1 is a transfer point, not a storage location."
            )

        return value
