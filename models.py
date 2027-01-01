
class Party:

    def __init__(self, party_id, name, guests, arrival_time):
        self.party_id = party_id
        self.name = name
        self.guests = guests
        self.arrival_time = arrival_time
        self.status = "Waiting"
        self.table_id = None
        self.seated_at = None

    def get_details(self):
        return {
            "party_id": self.party_id,
            "name": self.name,
            "guests": self.guests,
            "arrival_time": self.arrival_time,
            "status": self.status,
            "table_id": self.table_id,
            "seated_at": self.seated_at
        }


class Table:

    def __init__(self, table_id, capacity, occupied_until=None):
        self.table_id = table_id
        self.capacity = capacity
        self.occupied_until = occupied_until

    def is_available(self, current_time):
        if self.occupied_until is None:
            return True

        from datetime import datetime

        return datetime.fromisoformat(
            self.occupied_until
        ) <= current_time

    def get_details(self):
        return {
            "table_id": self.table_id,
            "capacity": self.capacity,
            "occupied_until": self.occupied_until
        }
