from django.urls import path

from .views import (
    LoginView,
    RefreshTokenView,
    CurrentUserView,
    UserListCreateView,
    UserDetailView,
    AdminPasswordResetView,
)


urlpatterns = [
    # Authentication
    path(
        "auth/token/",
        LoginView.as_view(),
        name="token_obtain_pair"
    ),

    path(
        "auth/token/refresh/",
        RefreshTokenView.as_view(),
        name="token_refresh"
    ),

    # Current user
    path(
        "me/",
        CurrentUserView.as_view(),
        name="current_user"
    ),

    # User administration
    path(
        "users/",
        UserListCreateView.as_view(),
        name="user_list_create"
    ),

    path(
        "users/<int:pk>/",
        UserDetailView.as_view(),
        name="user_detail"
    ),

    path(
        "users/<int:pk>/set-password/",
        AdminPasswordResetView.as_view(),
        name="admin_password_reset"
    ),
]