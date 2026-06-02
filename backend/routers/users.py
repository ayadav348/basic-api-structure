"""
routers/users.py
-----------------
Defines all the HTTP endpoints related to users.

An APIRouter is like a mini FastAPI app. We group related routes here and then
"include" this router in main.py. Each function below maps one HTTP method +
path to a piece of logic in crud.py.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
from database import get_db

# prefix means every path here is automatically prefixed with /users.
# tags groups these endpoints together in the /docs page.
router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    CREATE -> POST /users

    FastAPI validates the request body against UserCreate automatically.
    We reject duplicate usernames/emails with a 400 error before inserting.
    """
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    if crud.get_user_by_username(db, user.username):
        raise HTTPException(status_code=400, detail="Username already taken")
    return crud.create_user(db, user)


@router.get("", response_model=List[schemas.UserOut])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    READ (many) -> GET /users

    Supports ?skip= and ?limit= query parameters for pagination.
    """
    return crud.get_users(db, skip=skip, limit=limit)


@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    READ (one) -> GET /users/{user_id}

    Returns a 404 if no user has that id.
    """
    db_user = crud.get_user(db, user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.put("/{user_id}", response_model=schemas.UserOut)
def update_user(
    user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)
):
    """
    UPDATE -> PUT /users/{user_id}

    Accepts a partial body and updates only the provided fields.
    """
    db_user = crud.update_user(db, user_id, user)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    DELETE -> DELETE /users/{user_id}

    Removes the user and confirms with a small JSON message.
    """
    db_user = crud.delete_user(db, user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"detail": f"User {user_id} deleted"}
