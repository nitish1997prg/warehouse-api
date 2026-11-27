
from datetime import timedelta

from django.utils import timezone

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAuditorOrAdmin
from apps.warehouse.constants import STORAGE_CAPACITY
from apps.warehouse.models import Pallet
from apps.warehouse.serializers import PalletReadSerializer

from .models import OccupancySnapshot


class DashboardSummaryView(APIView):
    """
    Return current warehouse statistics and pallet information.
    """

    permission_classes = [IsAuthenticated, IsAuditorOrAdmin]

    def get(self, request):

        storage_capacity = STORAGE_CAPACITY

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

        free_count = storage_capacity - occupied_count

        total_pallets = Pallet.objects.count()

        active_pallets_queryset = (
            Pallet.objects.filter(
                status=Pallet.Status.ACTIVE
            )
            .select_related("location")
            .order_by("location__code")
        )

        unloaded_pallets_queryset = (
            Pallet.objects.filter(
                status=Pallet.Status.UNLOADED,
                unloaded_at__isnull=False,
            )
            .select_related("location")
            .order_by("-unloaded_at")[:5]
        )

        active_count = Pallet.objects.filter(
            status=Pallet.Status.ACTIVE
        ).count()

        unloaded_count = Pallet.objects.filter(
            status=Pallet.Status.UNLOADED
        ).count()

        occupancy_percentage = (
            round((occupied_count / storage_capacity) * 100, 2)
            if storage_capacity
            else 0
        )

        return Response({
            "storage_capacity": storage_capacity,
            "occupied_count": occupied_count,
            "free_count": free_count,
            "occupancy_percentage": occupancy_percentage,

            "total_pallets": total_pallets,
            "active_pallet_count": active_count,
            "unloaded_pallet_count": unloaded_count,

            "active_pallets": PalletReadSerializer(
                active_pallets_queryset,
                many=True
            ).data,

            "recently_unloaded": PalletReadSerializer(
                unloaded_pallets_queryset,
                many=True
            ).data,
        })


class DashboardHistoryView(APIView):
    """
    Return the last seven calendar days of occupancy snapshots.

    Missing snapshots are represented as null rather than
    incorrectly treating them as zero occupancy.
    """

    permission_classes = [IsAuthenticated, IsAuditorOrAdmin]

    def get(self, request):

        today = timezone.localdate()

        start_date = today - timedelta(days=6)

        snapshots = OccupancySnapshot.objects.filter(
            snapshot_date__gte=start_date,
            snapshot_date__lte=today,
        )

        snapshot_by_date = {
            snapshot.snapshot_date: snapshot
            for snapshot in snapshots
        }

        history = []

        for offset in range(7):

            snapshot_date = start_date + timedelta(days=offset)

            snapshot = snapshot_by_date.get(snapshot_date)

            if snapshot is None:
                occupied = None
                free = None
                has_snapshot = False

            else:
                occupied = snapshot.occupied_count
                free = STORAGE_CAPACITY - occupied
                has_snapshot = True

            history.append({
                "date": snapshot_date.isoformat(),
                "occupied_count": occupied,
                "free_count": free,
                "has_snapshot": has_snapshot,
            })

        return Response({
            "period_days": 7,
            "storage_capacity": STORAGE_CAPACITY,
            "history": history,
        })
