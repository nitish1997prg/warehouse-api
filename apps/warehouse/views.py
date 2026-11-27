
from django.db.models import Prefetch
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Location, Pallet, Shuttle
from .serializers import (
    LocationReadSerializer,
    PalletReadSerializer,
    ShuttleReadSerializer,
)


def get_locations_queryset():
    """
    Return all warehouse locations with their active
    pallets prefetched.
    """

    active_pallets = Pallet.objects.filter(
        status=Pallet.Status.ACTIVE
    ).select_related("location")

    return Location.objects.order_by("code").prefetch_related(
        Prefetch(
            "pallets",
            queryset=active_pallets,
            to_attr="active_pallets",
        )
    )


class LocationListView(generics.ListAPIView):

    serializer_class = LocationReadSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return get_locations_queryset()


class LocationDetailView(generics.RetrieveAPIView):

    serializer_class = LocationReadSerializer

    permission_classes = [IsAuthenticated]

    lookup_field = "code"

    def get_queryset(self):
        return get_locations_queryset()


class PalletDetailView(generics.RetrieveAPIView):

    serializer_class = PalletReadSerializer

    permission_classes = [IsAuthenticated]

    queryset = Pallet.objects.select_related(
        "location"
    )


class ShuttleStatusView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        shuttle = Shuttle.objects.order_by("id").first()

        if shuttle is None:
            return Response(
                {"detail": "Shuttle not configured."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ShuttleReadSerializer(shuttle)

        return Response(serializer.data)
