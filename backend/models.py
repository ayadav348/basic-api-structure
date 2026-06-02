"""
models.py
---------
Defines the database tables as Python classes (the "ORM models").

SQLAlchemy maps each class to a table and each attribute to a column. We never
write raw SQL to create or query the table; SQLAlchemy generates it for us based
on these definitions.
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.sql import func

from database import Base


class User(Base):
    """Represents a single row in the 'users' table."""

    __tablename__ = "users"

    # Primary key: a unique auto-incrementing integer. index=True speeds up
    # lookups by id.
    id = Column(Integer, primary_key=True, index=True)

    # unique=True means the database will reject two users with the same
    # username or email. nullable=False means the field is required.
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)

    # Optional display name.
    full_name = Column(String(255), nullable=True)

    # A simple flag we can flip instead of deleting a user.
    is_active = Column(Boolean, default=True, nullable=False)

    # server_default=func.now() tells PostgreSQL to fill in the current
    # timestamp when the row is created. onupdate keeps updated_at fresh.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
