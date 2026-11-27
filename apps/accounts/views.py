
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .permissions import IsAdmin
from .serializers import (
    UserSerializer,
    AdminUserCreateSerializer,
    AdminUserUpdateSerializer,
    AdminPasswordResetSerializer,
)

User = get_user_model()


class LoginView(TokenObtainPairView):
    """
    Obtain access and refresh tokens.
    """

    permission_classes = [AllowAny]


class RefreshTokenView(TokenRefreshView):
    """
    Exchange a refresh token for a new access token.
    """

    permission_classes = [AllowAny]


class CurrentUserView(generics.RetrieveAPIView):
    """
    Return the currently authenticated user.
    """

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserListCreateView(generics.ListCreateAPIView):
    """
    Admin can list existing users and create new accounts.
    """

    permission_classes = [IsAdmin]
    queryset = User.objects.all().order_by("username")

    def get_serializer_class(self):
        if self.request.method == "POST":
            return AdminUserCreateSerializer

        return UserSerializer


class UserDetailView(generics.UpdateAPIView):
    """
    Admin can update and deactivate non-admin accounts.

    DELETE performs a soft deactivation rather than deleting
    the user's historical identity.
    """

    serializer_class = AdminUserUpdateSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.exclude(
            role=User.Role.ADMIN
        )

    def delete(self, request, *args, **kwargs):
        user = self.get_object()

        user.is_active = False
        user.save(update_fields=["is_active"])

        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminPasswordResetView(APIView):
    """
    Admin can reset a user's password.
    """

    permission_classes = [IsAdmin]

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)

        serializer = AdminPasswordResetSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        user.set_password(
            serializer.validated_data["new_password"]
        )

        user.save(update_fields=["password"])

        return Response(
            {"message": "Password reset successfully."},
            status=status.HTTP_200_OK
        )
