"""
models/user.py
--------------
Admin user model used by Flask-Login for officer authentication.
Passwords are stored as Werkzeug password hashes — never plain text.
"""

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from models import db


class User(UserMixin, db.Model):
    """
    Represents an authenticated traffic officer / admin.

    Flask-Login expects the following interface (provided by UserMixin):
      - is_authenticated
      - is_active
      - is_anonymous
      - get_id()
    """

    __tablename__ = "user"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin      = db.Column(db.Boolean, default=True)

    # ── Password helpers ──────────────────────────────────────────────────────
    def set_password(self, plain_password: str) -> None:
        """Hash and store a plain-text password."""
        self.password_hash = generate_password_hash(plain_password)

    def check_password(self, plain_password: str) -> bool:
        """Return True if the supplied password matches the stored hash."""
        return check_password_hash(self.password_hash, plain_password)

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"
