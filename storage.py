
import json
import os

from config import PARTIES_FILE, TABLES_FILE, TABLE_CAPACITIES


class Storage:

    def __init__(self):

        os.makedirs("data", exist_ok=True)

        if not os.path.exists(PARTIES_FILE):
            self.save(PARTIES_FILE, [])

        if not os.path.exists(TABLES_FILE):
            tables = []

            for index, capacity in enumerate(TABLE_CAPACITIES, start=1):
                tables.append({
                    "table_id": f"T{index}",
                    "capacity": capacity,
                    "occupied_until": None
                })

            self.save(TABLES_FILE, tables)

    def load(self, filename):

        with open(filename, "r") as file:
            return json.load(file)

    def save(self, filename, data):

        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

    def get_parties(self):
        return self.load(PARTIES_FILE)

    def save_parties(self, parties):
        self.save(PARTIES_FILE, parties)

    def get_tables(self):
        return self.load(TABLES_FILE)

    def save_tables(self, tables):
        self.save(TABLES_FILE, tables)
