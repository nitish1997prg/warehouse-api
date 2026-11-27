from django.urls import path

from .views import (
    LocationListView,
    LocationDetailView,
    PalletDetailView,
    ShuttleStatusView,
)


urlpatterns = [
    path(
        "locations/",
        LocationListView.as_view(),
        name="location_list",
    ),

    path(
        "locations/<str:code>/",
        LocationDetailView.as_view(),
        name="location_detail",
    ),

    path(
        "pallets/<int:pk>/",
        PalletDetailView.as_view(),
        name="pallet_detail",
    ),

    path(
        "shuttle/",
        ShuttleStatusView.as_view(),
        name="shuttle_status",
    ),
]