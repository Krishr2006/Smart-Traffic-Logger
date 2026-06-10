"""
models/violation.py
-------------------
SQLAlchemy ORM model for a traffic violation record.
Each violation maps to one row in the `violation` table.
"""

from datetime import datetime
from models import db


class Violation(db.Model):
    """
    Represents a single traffic violation challan.

    Fields
    ------
    id              : Auto-incrementing primary key.
    vehicle_number  : Registration number of the vehicle (e.g. TN09AB1234).
    violation_type  : Category of the offence (e.g. Overspeeding, No Helmet).
    location        : Where the violation was observed.
    date            : Date of the violation (stored as Python date).
    fine_amount     : Penalty amount in INR.
    status          : "Unpaid" (default) or "Paid".
    qr_code_path    : Relative path to the generated QR image (static/qrcodes/…).
    created_at      : Server timestamp when the record was inserted.
    """

    __tablename__ = "violation"

    # ── Primary key ──────────────────────────────────────────────────────────
    id = db.Column(db.Integer, primary_key=True)

    # ── Core violation data ───────────────────────────────────────────────────
    vehicle_number = db.Column(db.String(20), nullable=False, index=True)
    violation_type = db.Column(db.String(100), nullable=False)
    location       = db.Column(db.String(200), nullable=False)
    date           = db.Column(db.Date, nullable=False)
    fine_amount    = db.Column(db.Float, nullable=False)

    # ── Status tracking ───────────────────────────────────────────────────────
    status = db.Column(db.String(10), nullable=False, default="Unpaid")

    # ── QR code asset ────────────────────────────────────────────────────────
    qr_code_path = db.Column(db.String(300), nullable=True)

    # ── Audit timestamp ───────────────────────────────────────────────────────
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Helpers ───────────────────────────────────────────────────────────────
    def is_paid(self) -> bool:
        """Return True when the fine has been cleared."""
        return self.status == "Paid"

    def mark_paid(self) -> None:
        """Flip status to Paid."""
        self.status = "Paid"

    def __repr__(self) -> str:
        return (
            f"<Violation id={self.id} vehicle={self.vehicle_number!r} "
            f"type={self.violation_type!r} status={self.status!r}>"
        )
