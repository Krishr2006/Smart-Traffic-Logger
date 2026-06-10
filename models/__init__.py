"""
models/__init__.py
------------------
Initializes the SQLAlchemy db instance that is shared across all models.
Import `db` from here to avoid circular imports.
"""

from flask_sqlalchemy import SQLAlchemy

# Single shared db instance — imported by models and app factory
db = SQLAlchemy()
