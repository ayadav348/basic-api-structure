"""
main.py
-------
The application entry point. Run it with:

    uvicorn main:app --reload

What it does:
1. Creates the FastAPI application object.
2. Creates the database tables (if they don't already exist).
3. Enables CORS so the frontend HTML files can call the API from the browser.
4. Registers the users router and a /stats endpoint.
"""

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import engine, get_db
from routers import users

# Create all tables defined by our ORM models. This is safe to run repeatedly:
# SQLAlchemy only creates tables that don't already exist. (For real production
# schema changes you'd use a migration tool like Alembic.)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BasicAPIStructure",
    description="A simple FastAPI CRUD API for managing users.",
    version="1.0.0",
)

# CORS (Cross-Origin Resource Sharing) middleware.
# Browsers block JavaScript from calling an API on a different origin unless the
# API explicitly allows it. Since the frontend is opened as a file / different
# port, we allow all origins here. Tighten this list for production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all the /users routes defined in routers/users.py.
app.include_router(users.router)


@app.get("/")
def root():
    """Simple health-check so you can confirm the API is running."""
    return {"message": "BasicAPIStructure API is running. Visit /docs for the API."}


@app.get("/stats", response_model=schemas.Stats, tags=["stats"])
def stats(db: Session = Depends(get_db)):
    """Aggregate user counts shown on the dashboard."""
    return crud.get_stats(db)
