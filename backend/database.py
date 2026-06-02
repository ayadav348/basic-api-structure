"""
database.py
-----------
Sets up the connection to the PostgreSQL database using SQLAlchemy.

Key objects exported from this module:
- engine:      The low-level connection to PostgreSQL.
- SessionLocal: A factory that produces database "sessions" (a unit of work).
- Base:        The base class that all ORM models inherit from.
- get_db:      A FastAPI dependency that hands a session to a route and
               guarantees it is closed afterwards.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Load variables defined in the .env file into the environment.
load_dotenv()

# The connection string tells SQLAlchemy where the database lives and how to
# log in. Format: postgresql://USER:PASSWORD@HOST:PORT/DATABASE_NAME
# We fall back to a sensible local default if DATABASE_URL is not set.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/basicapi",
)

# The engine is the central source of database connectivity. pool_pre_ping
# checks that a pooled connection is still alive before using it, which avoids
# "stale connection" errors after the database has been idle.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal is a class. Each instance is a database session/transaction.
# autocommit=False and autoflush=False give us explicit control over when data
# is written, which is the standard, safe pattern.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Every ORM model (see models.py) inherits from this Base. SQLAlchemy uses it
# to keep track of all tables so it can create them.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that provides a database session to a route handler.

    Using `yield` makes this a generator-based dependency: FastAPI runs the
    code up to `yield` before the request, injects the `db` session into the
    route, then runs the `finally` block after the response is sent. This
    guarantees the session is always closed, even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
