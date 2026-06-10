"""
routes/public.py
----------------
Blueprint: public
URL prefix: /public

Public-facing routes that require NO login.
Anyone who scans the QR code on a challan lands here.

  GET /public/status/<violation_id>  → show violation details & payment status
"""

from flask import Blueprint, render_template
from models.violation import Violation

# ── Blueprint definition ──────────────────────────────────────────────────────
public_bp = Blueprint("public", __name__, url_prefix="/public")


# ── Route: Public Status Page ─────────────────────────────────────────────────
@public_bp.route("/status/<int:violation_id>")
def status(violation_id):
    """
    Public page showing violation details and payment status.
    Reached by scanning the QR code on the challan.
    No authentication required.
    """
    violation = Violation.query.get_or_404(violation_id)
    return render_template("public_status.html", violation=violation)
