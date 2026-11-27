from django.urls import path

from .views import (
    DashboardSummaryView,
    DashboardHistoryView,
)


urlpatterns = [
    path(
        "dashboard/summary/",
        DashboardSummaryView.as_view(),
        name="dashboard_summary",
    ),

    path(
        "dashboard/history/",
        DashboardHistoryView.as_view(),
        name="dashboard_history",
    ),
]