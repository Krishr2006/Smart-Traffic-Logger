"""
routes/admin.py
---------------
Blueprint: admin
URL prefix: /admin

Handles officer authentication:
  GET  /admin/login   → show login form
  POST /admin/login   → authenticate and create session
  GET  /admin/logout  → destroy session
  GET  /admin/        → admin dashboard (summary statistics)
"""

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from flask_login import login_user, logout_user, login_required, current_user

from models import db
from models.user import User
from models.violation import Violation

# ── Blueprint definition ──────────────────────────────────────────────────────
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ── Route: Login ──────────────────────────────────────────────────────────────
@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    """Render login form (GET) and authenticate the officer (POST)."""

    # Already logged-in officers go straight to the dashboard
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f"Welcome back, {user.username}! 👮", "success")

            # Redirect to the page the user originally tried to access
            next_page = request.args.get("next")
            return redirect(next_page or url_for("admin.dashboard"))

        flash("Invalid username or password. Please try again.", "danger")

    return render_template("admin/login.html")


# ── Route: Logout ─────────────────────────────────────────────────────────────
@admin_bp.route("/logout")
@login_required
def logout():
    """Destroy the current session and redirect to the login page."""
    logout_user()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("admin.login"))


# ── Route: Admin Dashboard ────────────────────────────────────────────────────
@admin_bp.route("/")
@login_required
def dashboard():
    """
    Show a summary dashboard with statistics:
      - Total violations
      - Paid / Unpaid counts
      - Total fines collected vs outstanding
      - Recent 5 violations
    """
    total       = Violation.query.count()
    paid_count  = Violation.query.filter_by(status="Paid").count()
    unpaid_count = total - paid_count

    # Fine totals
    all_violations   = Violation.query.all()
    total_fines      = sum(v.fine_amount for v in all_violations)
    collected_fines  = sum(v.fine_amount for v in all_violations if v.is_paid())
    outstanding_fines = total_fines - collected_fines

    # Violation type breakdown (for a simple bar summary)
    from sqlalchemy import func
    type_counts = (
        db.session.query(Violation.violation_type, func.count(Violation.id))
        .group_by(Violation.violation_type)
        .order_by(func.count(Violation.id).desc())
        .all()
    )

    # Five most recent entries
    recent = (
        Violation.query
        .order_by(Violation.created_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total=total,
        paid_count=paid_count,
        unpaid_count=unpaid_count,
        total_fines=total_fines,
        collected_fines=collected_fines,
        outstanding_fines=outstanding_fines,
        type_counts=type_counts,
        recent=recent,
    )
