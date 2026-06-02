"""
schemas.py
----------
Pydantic models that define the SHAPE of data going in and out of the API.

Why two sets of models (ORM in models.py AND Pydantic here)?
- ORM models (models.py) describe the database table.
- Pydantic schemas describe the JSON request/response and validate it.

Keeping them separate means we can, for example, accept a password on input
but never include it in output. It also gives us automatic request validation
and the interactive /docs documentation for free.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    """Fields shared by creating and reading a user."""

    username: str
    email: EmailStr  # EmailStr validates the string is a real email format.
    full_name: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    """
    Shape of the body for POST /users.
    Inherits everything from UserBase; no extra fields needed for now.
    """

    pass


class UserUpdate(BaseModel):
    """
    Shape of the body for PUT /users/{id}.

    Every field is Optional so the client can send only the fields they want to
    change (a partial update). Unset fields are left untouched.
    """

    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None


class UserOut(UserBase):
    """
    Shape of the data returned BY the API (the response model).
    Adds the database-generated fields the client should see.
    """

    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        # from_attributes lets Pydantic read data straight from a SQLAlchemy
        # ORM object (e.g. user.id) instead of requiring a dict.
        from_attributes = True


class Stats(BaseModel):
    """Shape of the response for GET /stats."""

    total_users: int
    active_users: int
    inactive_users: int
