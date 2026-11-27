
import os
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.dashboard.models import OccupancySnapshot
from apps.warehouse.constants import STORAGE_CAPACITY
from apps.warehouse.models import Pallet


class Command(BaseCommand):

    help = "Seed demo users, warehouse data and occupancy history."

    def get_demo_credentials(self):

        configuration = [
            (
                "ADMIN",
                User.Role.ADMIN,
            ),
            (
                "AUDITOR",
                User.Role.AUDITOR,
            ),
            (
                "TECHNICIAN",
                User.Role.TECHNICIAN,
            ),
        ]

        credentials = []

        for role_name, role in configuration:

            username_key = f"EVAL_{role_name}_USERNAME"
            password_key = f"EVAL_{role_name}_PASSWORD"

            username = os.environ.get(username_key, "").strip()
            password = os.environ.get(password_key, "")

            if not username:
                raise CommandError(
                    f"Missing environment variable: {username_key}"
                )

            if not password:
                raise CommandError(
                    f"Missing environment variable: {password_key}"
                )

            if not 12 <= len(password) <= 128:
                raise CommandError(
                    f"{password_key} must contain 12-128 characters."
                )

            if any(char.isspace() for char in password):
                raise CommandError(
                    f"{password_key} must not contain whitespace."
                )

            credentials.append({
                "username": username,
                "password": password,
                "role": role,
            })

        usernames = [item["username"] for item in credentials]

        if len(set(usernames)) != len(usernames):
            raise CommandError(
                "Each demo account must have a different username."
            )

        return credentials

    def seed_users(self, credentials):

        for item in credentials:

            user, created = User.objects.get_or_create(
                username=item["username"],
                defaults={
                    "role": item["role"],
                    "is_active": True,
                },
            )

            # Make sure the demo account always has
            # the expected application role and credentials.

            user.role = item["role"]
            user.is_active = True
            user.set_password(item["password"])

            user.save(
                update_fields=[
                    "role",
                    "is_active",
                    "password",
                ]
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"{'Created' if created else 'Updated'} "
                    f"demo user: {user.username} ({user.role})"
                )
            )

    def seed_history(self):

        today = timezone.localdate()

        # Reproducible synthetic occupancy for the
        # previous six calendar days.
        historical_counts = [6, 7, 8, 7, 9, 8]

        for offset, occupied in enumerate(historical_counts):

            snapshot_date = today - timedelta(
                days=6 - offset
            )

            OccupancySnapshot.objects.get_or_create(
                snapshot_date=snapshot_date,
                defaults={
                    "occupied_count": occupied,
                },
            )

        # Today's baseline represents the actual active
        # warehouse occupancy when the seed runs.

        current_occupied = (
            Pallet.objects.filter(
                status=Pallet.Status.ACTIVE,
                location__isnull=False,
                location__is_transfer=False,
            )
            .values("location_id")
            .distinct()
            .count()
        )

        if current_occupied > STORAGE_CAPACITY:
            raise CommandError(
                "Current warehouse occupancy exceeds capacity."
            )

        OccupancySnapshot.objects.get_or_create(
            snapshot_date=today,
            defaults={
                "occupied_count": current_occupied,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Seven-day occupancy history created/verified."
            )
        )

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write("Starting demo data seeding...")

        # Validate all credentials before making changes.
        credentials = self.get_demo_credentials()

        # Create the locations, sample pallets and shuttle.
        call_command("seed_warehouse")

        # Create or update the three demo accounts.
        self.seed_users(credentials)

        # Create reproducible historical snapshots.
        self.seed_history()

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data seeding completed successfully."
            )
        )
