
from rest_framework.permissions import BasePermission

from .models import User


class IsAdmin(BasePermission):
    """
    Only application administrators can access the resource.
    """

    message = "Administrator access required."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsAuditorOrAdmin(BasePermission):
    """
    Auditors and administrators can access the resource.
    """

    message = "Auditor or administrator access required."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in [
                User.Role.ADMIN,
                User.Role.AUDITOR,
            ]
        )


class IsTechnicianOrAdmin(BasePermission):
    """
    Technicians and administrators can access the resource.
    """

    message = "Technician or administrator access required."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role in [
                User.Role.ADMIN,
                User.Role.TECHNICIAN,
            ]
        )
