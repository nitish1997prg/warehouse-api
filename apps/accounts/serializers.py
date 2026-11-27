
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Safe representation of an application user.
    Never exposes the password hash.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
        ]
        read_only_fields = fields


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """
    Admin-only account creation.
    New application accounts can be Auditor or Technician.
    """

    password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    role = serializers.ChoiceField(
        choices=[
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ]
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "role",
        ]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            **validated_data
        )


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    """
    Admin can change application roles and access status.
    """

    role = serializers.ChoiceField(
        choices=[
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ],
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "role",
            "is_active",
        ]


class AdminPasswordResetSerializer(serializers.Serializer):
    """
    Admin can set a new password for a user.
    """

    new_password = serializers.CharField(
        write_only=True,
        trim_whitespace=False,
    )

    def validate_new_password(self, value):
        validate_password(value)
        return value
