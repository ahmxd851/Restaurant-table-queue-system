
from datetime import datetime, timedelta
from uuid import uuid4

from config import AVERAGE_DINING_MINUTES
from models import Party, Table


class RestaurantService:

    def __init__(self, storage):
        self.storage = storage

    def add_party(self, name, guests):

        name = name.strip()

        if not name:
            raise ValueError("Please enter customer name.")

        try:
            guests = int(guests)
        except ValueError:
            raise ValueError("Guest quantity must be a number.")

        if guests < 1:
            raise ValueError("At least one guest is required.")

        tables = self.storage.get_tables()

        if not any(t["capacity"] >= guests for t in tables):
            raise ValueError("No table has enough capacity for this party.")

        parties = self.storage.get_parties()

        party = Party(
            str(uuid4()),
            name,
            guests,
            datetime.now().isoformat(timespec="seconds")
        )

        parties.append(party.get_details())

        self.storage.save_parties(parties)

        return party

    def get_waiting_estimates(self):

        parties = self.storage.get_parties()
        tables = self.storage.get_tables()

        now = datetime.now()

        waiting = [
            p for p in parties
            if p["status"] == "Waiting"
        ]

        waiting.sort(key=lambda p: p["arrival_time"])

        simulated_tables = []

        for table in tables:

            if table["occupied_until"]:
                available = datetime.fromisoformat(
                    table["occupied_until"]
                )
            else:
                available = now

            simulated_tables.append({
                "table_id": table["table_id"],
                "capacity": table["capacity"],
                "available": available
            })

        estimates = []

        for party in waiting:

            suitable = [
                t for t in simulated_tables
                if t["capacity"] >= party["guests"]
            ]

            if not suitable:
                wait_minutes = None
            else:

                selected = min(
                    suitable,
                    key=lambda t: t["available"]
                )

                start_time = max(now, selected["available"])

                wait_minutes = max(
                    0,
                    int((start_time - now).total_seconds() // 60)
                )

                selected["available"] = (
                    start_time +
                    timedelta(minutes=AVERAGE_DINING_MINUTES)
                )

            estimates.append({
                "party": party,
                "wait_minutes": wait_minutes
            })

        return estimates

    def seat_next_party(self):

        estimates = self.get_waiting_estimates()

        if not estimates:
            raise ValueError("There are no waiting customers.")

        next_party = estimates[0]["party"]

        parties = self.storage.get_parties()
        tables = self.storage.get_tables()

        now = datetime.now()

        suitable = []

        for table in tables:

            table_object = Table(
                table["table_id"],
                table["capacity"],
                table["occupied_until"]
            )

            if (
                table_object.capacity >= next_party["guests"]
                and table_object.is_available(now)
            ):
                suitable.append(table)

        if not suitable:

            wait = estimates[0]["wait_minutes"]

            if wait is None:
                raise ValueError("No suitable table is available.")

            raise ValueError(
                f"No table is available yet. Estimated wait: {wait} minutes."
            )

        selected_table = min(
            suitable,
            key=lambda t: t["capacity"]
        )

        next_party["status"] = "Seated"
        next_party["table_id"] = selected_table["table_id"]
        next_party["seated_at"] = now.isoformat(timespec="seconds")

        selected_table["occupied_until"] = (
            now + timedelta(minutes=AVERAGE_DINING_MINUTES)
        ).isoformat(timespec="seconds")

        self.storage.save_parties(parties)
        self.storage.save_tables(tables)

        return next_party

    def complete_table(self, table_id):

        tables = self.storage.get_tables()
        parties = self.storage.get_parties()

        selected_table = next(
            (t for t in tables if t["table_id"] == table_id),
            None
        )

        if selected_table is None:
            raise ValueError("Table not found.")

        active_party = next(
            (
                p for p in parties
                if p["table_id"] == table_id
                and p["status"] == "Seated"
            ),
            None
        )

        if active_party is None:
            raise ValueError("This table has no active customer.")

        active_party["status"] = "Completed"
        active_party["table_id"] = None

        selected_table["occupied_until"] = None

        self.storage.save_parties(parties)
        self.storage.save_tables(tables)

    def get_table_status(self):

        tables = self.storage.get_tables()
        parties = self.storage.get_parties()

        now = datetime.now()

        result = []

        for table in tables:

            occupied = (
                table["occupied_until"] is not None
                and datetime.fromisoformat(
                    table["occupied_until"]
                ) > now
            )

            customer = next(
                (
                    p["name"] for p in parties
                    if p["table_id"] == table["table_id"]
                    and p["status"] == "Seated"
                ),
                "-"
            )

            result.append({
                "table_id": table["table_id"],
                "capacity": table["capacity"],
                "status": "Occupied" if occupied else "Available",
                "customer": customer
            })

        return result
