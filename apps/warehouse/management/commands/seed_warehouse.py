
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.warehouse.models import Location, Pallet, Shuttle


class Command(BaseCommand):

    help = "Create initial warehouse locations, pallets and shuttle."

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write("Seeding warehouse data...")

        # 1. Create the 25 warehouse locations.

        for column in "ABCDE":
            for row in range(1, 6):

                code = f"{column}{row}"

                Location.objects.update_or_create(
                    code=code,
                    defaults={
                        "is_transfer": code == "A1"
                    }
                )

        self.stdout.write(
            self.style.SUCCESS("Created/verified 25 locations.")
        )

        # 2. Create the shuttle.

        shuttle, created = Shuttle.objects.get_or_create(
            identifier="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_percentage": 87,
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Shuttle {'created' if created else 'already exists'}: "
                f"{shuttle.identifier}"
            )
        )

        # 3. Create sample pallets.

        sample_pallets = [
            {
                "pallet_number": "PAL-1001",
                "barcode": "BC-1001",
                "product_name": "Wireless Keyboard",
                "quantity": 120,
                "location_code": "A2",
            },
            {
                "pallet_number": "PAL-1002",
                "barcode": "BC-1002",
                "product_name": "Wireless Mouse",
                "quantity": 200,
                "location_code": "B3",
            },
            {
                "pallet_number": "PAL-1003",
                "barcode": "BC-1003",
                "product_name": "USB-C Cable",
                "quantity": 350,
                "location_code": "C4",
            },
        ]

        for item in sample_pallets:


            location = Location.objects.get(
                code=item["location_code"]
            )

            existing_pallet = Pallet.objects.filter(
                pallet_number=item["pallet_number"]
            ).first()

            # Never modify an existing pallet.
            if existing_pallet:
                self.stdout.write(
                    f"Already exists: {existing_pallet.pallet_number}"
                )
                continue

            # Don't reuse an existing barcode.
            if Pallet.objects.filter(
                barcode=item["barcode"]
            ).exists():
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping {item['pallet_number']}: "
                        "barcode already belongs to another pallet."
                    )
                )
                continue

            # Don't overwrite an existing location assignment.
            occupied = Pallet.objects.filter(
                location=location,
                status=Pallet.Status.ACTIVE,
            ).exists()

            if occupied:
                self.stdout.write(
                    self.style.WARNING(
                        f"Skipping {item['pallet_number']}: "
                        f"{location.code} is already occupied."
                    )
                )
                continue

            pallet = Pallet.objects.create(
                pallet_number=item["pallet_number"],
                barcode=item["barcode"],
                product_name=item["product_name"],
                quantity=item["quantity"],
                location=location,
                status=Pallet.Status.ACTIVE,
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"Created: {pallet.pallet_number}"
                )
            )