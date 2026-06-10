"""
routes/violations.py
--------------------
Blueprint: violations
URL prefix: /violations

Handles all officer-facing CRUD operations:
  GET  /violations/             → list & filter all violations
  GET  /violations/add          → show add-violation form
  POST /violations/add          → create a new violation record + QR code
  POST /violations/<id>/pay     → mark a record as Paid
  GET  /violations/<id>/challan → printable challan with embedded QR
  GET  /violations/<id>/delete  → soft-delete (admin only)
"""

import os
import qrcode
from datetime import date, datetime

from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, current_app
)
from flask_login import login_required

from models import db
from models.violation import Violation

# ── Blueprint definition ──────────────────────────────────────────────────────
violations_bp = Blueprint("violations", __name__, url_prefix="/violations")

# Predefined violation categories shown in the dropdown
VIOLATION_TYPES = [
    "No Helmet",
    "Overspeeding",
    "Signal Jumping",
    "No Seat Belt",
    "Drunk Driving",
    "Wrong Side Driving",
    "No Parking",
    "Using Mobile While Driving",
    "Expired License",
    "No Insurance",
    "Triple Riding",
    "Overloading",
    "Other",
]


# ── Helper: QR Code Generator ────────────────────────────────────────────────
def generate_qr(violation_id: int) -> str:
    """
    Generate a QR code PNG that links to the public status page for
    the given violation_id.

    Returns the relative path (from static/) used in url_for('static', …).
    """
    base_url = current_app.config["BASE_URL"]
    public_url = f"{base_url}/public/status/{violation_id}"

    # Build the QR image
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=8,
        border=4,
    )
    qr.add_data(public_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    # Save to static/qrcodes/
    qr_folder = current_app.config["QR_CODE_FOLDER"]
    os.makedirs(qr_folder, exist_ok=True)
    filename = f"violation_{violation_id}.png"
    filepath = os.path.join(qr_folder, filename)
    img.save(filepath)

    # Return path relative to static/ for url_for('static', filename=…)
    return f"qrcodes/{filename}"


# ── Route: List & Search violations ──────────────────────────────────────────
@violations_bp.route("/", methods=["GET"])
@login_required
def list_violations():
    """
    Show all violations with optional filters:
      ?vehicle  – vehicle number substring match
      ?status   – Paid / Unpaid
      ?type     – violation type
      ?from_date / ?to_date – date range
    """
    query = Violation.query

    # ── Apply search filters ──────────────────────────────────────────────────
    vehicle    = request.args.get("vehicle", "").strip().upper()
    status     = request.args.get("status", "")
    v_type     = request.args.get("type", "")
    from_date  = request.args.get("from_date", "")
    to_date    = request.args.get("to_date", "")

    if vehicle:
        query = query.filter(Violation.vehicle_number.ilike(f"%{vehicle}%"))
    if status in ("Paid", "Unpaid"):
        query = query.filter(Violation.status == status)
    if v_type:
        query = query.filter(Violation.violation_type == v_type)
    if from_date:
        try:
            query = query.filter(
                Violation.date >= datetime.strptime(from_date, "%Y-%m-%d").date()
            )
        except ValueError:
            pass
    if to_date:
        try:
            query = query.filter(
                Violation.date <= datetime.strptime(to_date, "%Y-%m-%d").date()
            )
        except ValueError:
            pass

    # ── Pagination ────────────────────────────────────────────────────────────
    page     = request.args.get("page", 1, type=int)
    per_page = current_app.config["RECORDS_PER_PAGE"]
    pagination = query.order_by(Violation.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template(
        "history.html",
        violations=pagination.items,
        pagination=pagination,
        violation_types=VIOLATION_TYPES,
        # Pass back filter values so the form stays populated
        filters={
            "vehicle": vehicle, "status": status,
            "type": v_type, "from_date": from_date, "to_date": to_date,
        },
    )


# ── Route: Add violation ──────────────────────────────────────────────────────
@violations_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_violation():
    """Render the add-violation form (GET) and process submission (POST)."""

    if request.method == "POST":
        # ── Collect & validate form data ──────────────────────────────────────
        vehicle_number = request.form.get("vehicle_number", "").strip().upper()
        violation_type = request.form.get("violation_type", "").strip()
        location       = request.form.get("location", "").strip()
        date_str       = request.form.get("date", "")
        fine_amount    = request.form.get("fine_amount", "")

        errors = []
        if not vehicle_number:
            errors.append("Vehicle number is required.")
        if violation_type not in VIOLATION_TYPES:
            errors.append("Please select a valid violation type.")
        if not location:
            errors.append("Location is required.")

        # Parse date
        violation_date = None
        try:
            violation_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            if violation_date > date.today():
                errors.append("Violation date cannot be in the future.")
        except ValueError:
            errors.append("Invalid date format.")

        # Parse fine amount
        fine = None
        try:
            fine = float(fine_amount)
            if fine <= 0:
                errors.append("Fine amount must be a positive number.")
        except (ValueError, TypeError):
            errors.append("Invalid fine amount.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "add_violation.html",
                violation_types=VIOLATION_TYPES,
                form_data=request.form,
            )

        # ── Persist to database ───────────────────────────────────────────────
        new_violation = Violation(
            vehicle_number=vehicle_number,
            violation_type=violation_type,
            location=location,
            date=violation_date,
            fine_amount=fine,
            status="Unpaid",
        )
        db.session.add(new_violation)
        db.session.flush()           # Flush to get the auto-generated id

        # ── Generate QR code using the new record's id ────────────────────────
        qr_path = generate_qr(new_violation.id)
        new_violation.qr_code_path = qr_path

        db.session.commit()

        flash(
            f"✅ Violation challan #{new_violation.id} created for {vehicle_number}.",
            "success",
        )
        return redirect(url_for("violations.challan", violation_id=new_violation.id))

    # GET — show empty form
    return render_template(
        "add_violation.html",
        violation_types=VIOLATION_TYPES,
        form_data={},
    )


# ── Route: Mark as Paid ───────────────────────────────────────────────────────
@violations_bp.route("/<int:violation_id>/pay", methods=["POST"])
@login_required
def mark_paid(violation_id):
    """Update the violation status from Unpaid → Paid."""
    violation = Violation.query.get_or_404(violation_id)

    if violation.is_paid():
        flash(f"Challan #{violation_id} is already marked as Paid.", "info")
    else:
        violation.mark_paid()
        db.session.commit()
        flash(f"✅ Challan #{violation_id} marked as Paid successfully.", "success")

    # Return to wherever we came from (history or challan page)
    next_page = request.form.get("next") or url_for("violations.list_violations")
    return redirect(next_page)


# ── Route: Printable Challan ──────────────────────────────────────────────────
@violations_bp.route("/<int:violation_id>/challan", methods=["GET"])
@login_required
def challan(violation_id):
    """Show a printable challan with all details and embedded QR code."""
    violation = Violation.query.get_or_404(violation_id)
    return render_template("challan.html", violation=violation)


# ── Route: Delete violation (admin only) ─────────────────────────────────────
@violations_bp.route("/<int:violation_id>/delete", methods=["POST"])
@login_required
def delete_violation(violation_id):
    """Permanently delete a violation record."""
    violation = Violation.query.get_or_404(violation_id)

    # Remove QR code image if it exists
    if violation.qr_code_path:
        qr_file = os.path.join(current_app.static_folder, violation.qr_code_path)
        if os.path.exists(qr_file):
            os.remove(qr_file)

    db.session.delete(violation)
    db.session.commit()
    flash(f"🗑️ Challan #{violation_id} has been deleted.", "warning")
    return redirect(url_for("violations.list_violations"))
