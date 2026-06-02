"""
crud.py
-------
CRUD = Create, Read, Update, Delete.

This module contains the actual database logic. The route handlers in
routers/users.py stay thin and just call these functions. Keeping the database
code here makes it reusable and easy to test in isolation.
"""

from sqlalchemy.orm import Session

import models
import schemas


def get_user(db: Session, user_id: int):
    """Return a single user by primary key, or None if not found."""
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    """Return a user with the given email, or None. Used to prevent duplicates."""
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_username(db: Session, username: str):
    """Return a user with the given username, or None. Used to prevent duplicates."""
    return db.query(models.User).filter(models.User.username == username).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    """
    Return a list of users with pagination.
    - skip: how many rows to skip (offset).
    - limit: maximum number of rows to return.
    """
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate):
    """
    Insert a new user.
    1. Build a SQLAlchemy User object from the validated Pydantic data.
    2. add() stages it, commit() writes it to the DB, refresh() reloads it so
       we get the database-generated id and timestamps.
    """
    db_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user: schemas.UserUpdate):
    """
    Update an existing user, then return it (or None if it doesn't exist).

    exclude_unset=True gives us only the fields the client actually sent, so we
    perform a partial update instead of overwriting everything with None.
    """
    db_user = get_user(db, user_id)
    if db_user is None:
        return None

    update_data = user.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int):
    """
    Delete a user. Returns the deleted object, or None if it wasn't found.
    """
    db_user = get_user(db, user_id)
    if db_user is None:
        return None

    db.delete(db_user)
    db.commit()
    return db_user


def get_stats(db: Session):
    """Return aggregate counts used by the dashboard's stat cards."""
    total = db.query(models.User).count()
    active = db.query(models.User).filter(models.User.is_active == True).count()  # noqa: E712
    return {
        "total_users": total,
        "active_users": active,
        "inactive_users": total - active,
    }
