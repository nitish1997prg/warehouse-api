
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
    PalletLoadSerializer
)

from apps.accounts.permissions import IsTechnicianOrAdmin
from .services import load_pallet, unload_pallet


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



class PalletLoadView(APIView):

    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request):

        serializer = PalletLoadSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        pallet = load_pallet(
            **serializer.validated_data
        )

        response_serializer = PalletReadSerializer(pallet)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class PalletUnloadView(APIView):

    permission_classes = [IsTechnicianOrAdmin]

    def post(self, request, code):

        pallet = unload_pallet(
            location_code=code
        )

        return Response(
            {
                "message": "Pallet unloaded successfully.",
                "pallet": PalletReadSerializer(pallet).data,
            },
            status=status.HTTP_200_OK,
        )

