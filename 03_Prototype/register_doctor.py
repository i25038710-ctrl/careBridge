"""Local administrator utility for managing the CareBridge doctor registry."""

import argparse
from pathlib import Path

from carebridge.database import HospitalDatabase


parser = argparse.ArgumentParser(description="Register a doctor phone number in CareBridge.")
parser.add_argument("phone", help="Doctor phone number, preferably in international format")
parser.add_argument("name", help="Doctor display name")
arguments = parser.parse_args()

database = HospitalDatabase(Path(__file__).with_name("carebridge.db"))
normalized = database.register_doctor(arguments.phone, arguments.name)
print(f"Registered {arguments.name} with number ending {normalized[-4:]}")
