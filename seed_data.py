"""
seed_data.py
------------
Populates the database with realistic sample traffic violations for testing.
Run ONCE after setting up the project:

    python seed_data.py

This script is safe to run in development — it checks for existing data
before inserting to avoid duplicates.
"""

from datetime import date, timedelta
import random
import sys
import os

# Make sure the app module is importable
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from models import db
from models.violation import Violation
from routes.violations import generate_qr, VIOLATION_TYPES


# ── Sample data ─────────────────────────────────────────────────────
SAMPLE_VEHICLES = [
    "TN09AB1234", "TN22CD5678", "KA01MN9876", "MH14PQ3456",
    "DL7CAB0001", "TN45EF2222", "AP29GH5555", "KL07IJ8888",
    "RJ14KL3333", "GJ01RS7777",
]

SAMPLE_LOCATIONS = [
    "Anna Salai, Chennai",
    "Mount Road Junction, Chennai",
    "Velachery Main Road, Chennai",
    "Guindy Signal, Chennai",
    "Tambaram Bypass, Chennai",
    "OMR Thoraipakkam Signal, Chennai",
    "Porur Junction, Chennai",
    "Koyambedu Bus Stand, Chennai",
    "T Nagar, Pondy Bazaar, Chennai",
    "Adyar Signal, Chennai",
]

FINE_MAP = {
    "No Helmet": 500,
    "Overspeeding": 1000,
    "Signal Jumping": 1000,
    "No Seat Belt": 500,
    "Drunk Driving": 10000,
    "Wrong Side Driving": 500,
    "No Parking": 500,
    "Using Mobile While Driving": 1500,
    "Expired License": 5000,
    "No Insurance": 2000,
    "Triple Riding": 1000,
    "Overloading": 2000,
    "Other": 500,
}


def seed():
    """Insert 20 sample violations if the table is currently empty."""
    app = create_app("development")
    with app.app_context():

        existing = Violation.query.count()
        if existing > 0:
            print(f"ℹ️  Database already has {existing} violation(s). Skipping seed.")
            return

        print("🌱 Seeding database with sample violations …")
        today = date.today()

        for i in range(20):
            vehicle    = random.choice(SAMPLE_VEHICLES)
            v_type     = random.choice(VIOLATION_TYPES[:-1])   # skip "Other"
            location   = random.choice(SAMPLE_LOCATIONS)
            days_back  = random.randint(1, 90)
            v_date     = today - timedelta(days=days_back)
            fine       = FINE_MAP.get(v_type, 500)
            # Random some violations as already paid
            status     = "Paid" if random.random() < 0.35 else "Unpaid"

            v = Violation(
                vehicle_number=vehicle,
                violation_type=v_type,
                location=location,
                date=v_date,
                fine_amount=fine,
                status=status,
            )
            db.session.add(v)
            db.session.flush()      # get auto-generated id

            # Generate QR code for each record
            try:
                qr_path = generate_qr(v.id)
                v.qr_code_path = qr_path
            except Exception as e:
                print(f"  ⚠️  QR generation failed for violation {v.id}: {e}")

        db.session.commit()
        print(f"✅ Seeded 20 violation records successfully!")
        print("\nExample records:")
        for r in Violation.query.limit(5).all():
            print(f"  #{r.id}  {r.vehicle_number:<15} {r.violation_type:<30} "
                  f"₹{r.fine_amount:<6.0f} [{r.status}]")


if __name__ == "__main__":
    seed()
