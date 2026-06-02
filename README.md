# BasicAPIStructure

A small but complete full-stack example:

- **Backend:** a [FastAPI](https://fastapi.tiangolo.com/) REST API that supports
  **POST, GET, PUT, DELETE** (full CRUD) on a `users` table.
- **Database:** **PostgreSQL**, accessed through SQLAlchemy (an ORM).
- **Frontend:** two plain HTML pages styled with **Tailwind CSS** (a login page
  and a dashboard) that talk to the API from the browser using `fetch()`.

There is **no authentication** — the login page is visual only. It exists to
show a good-looking Tailwind page and to act as an entry point to the dashboard,
where you actually create, view, edit, and delete users.

---

## Table of contents

1. [The big picture (how it all fits together)](#1-the-big-picture)
2. [Project structure](#2-project-structure)
3. [Key concepts explained](#3-key-concepts-explained)
4. [The data flow, step by step](#4-the-data-flow-step-by-step)
5. [Every API endpoint](#5-every-api-endpoint)
6. [How to run it](#6-how-to-run-it)
7. [How to test it](#7-how-to-test-it)
8. [FAQ / talking points](#8-faq--talking-points)

---

## 1. The big picture

```
   ┌──────────────┐        HTTP (JSON)        ┌──────────────┐        SQL        ┌──────────────┐
   │   Browser    │  ───────────────────────► │   FastAPI    │  ───────────────► │  PostgreSQL  │
   │ (HTML + JS + │                           │   backend    │                   │   database   │
   │  Tailwind)   │  ◄─────────────────────── │  (Python)    │  ◄─────────────── │              │
   └──────────────┘     JSON response         └──────────────┘     rows          └──────────────┘
```

- The **browser** shows the pages and runs JavaScript. When you add or delete a
  user, JavaScript sends an HTTP request to the backend.
- **FastAPI** receives that request, validates it, runs some Python logic, and
  reads/writes the database.
- **PostgreSQL** permanently stores the user rows. This is why your data is
  still there after you restart the server — it lives in the database, not in
  memory.

The three layers only talk through well-defined interfaces: the browser knows
**JSON over HTTP**, the backend knows **SQL via SQLAlchemy**. You can change one
layer without rewriting the others.

---

## 2. Project structure

```
BasicAPIStructure/
├── backend/
│   ├── main.py            # App entry point: creates the app, CORS, tables, routes
│   ├── database.py        # Connects to PostgreSQL, provides DB sessions
│   ├── models.py          # The "User" table defined as a Python class (ORM)
│   ├── schemas.py         # Pydantic models = the shape/validation of JSON in & out
│   ├── crud.py            # The actual create/read/update/delete database functions
│   ├── routers/
│   │   └── users.py       # The HTTP endpoints (/users ...) that call crud.py
│   ├── requirements.txt   # Python dependencies
│   └── .env.example       # Template for your database connection string
└── frontend/
    ├── index.html         # Login page (Tailwind, visual only)
    └── dashboard.html     # Dashboard: stat cards + table + add/edit/delete
```

**Why so many files instead of one?** Each file has one job (this is called
*separation of concerns*). It keeps the code easy to read, test, and extend:

| File | Responsibility |
|------|----------------|
| `database.py` | *Where* is the database and how do we connect? |
| `models.py` | *What* does a row look like in the database? |
| `schemas.py` | *What* does the JSON look like coming in and going out? |
| `crud.py` | *How* do we actually read/write rows? |
| `routers/users.py` | *Which URL* triggers which action? |
| `main.py` | Glue that wires everything together and starts the app. |

---

## 3. Key concepts explained

These are the terms someone might ask you about.

### REST API
A style of building web APIs where you use **HTTP methods** to act on
**resources** (here, "users") identified by **URLs**:

| Action | HTTP method | Example URL |
|--------|-------------|-------------|
| Create | `POST`   | `POST /users` |
| Read (all) | `GET` | `GET /users` |
| Read (one) | `GET` | `GET /users/3` |
| Update | `PUT`    | `PUT /users/3` |
| Delete | `DELETE` | `DELETE /users/3` |

This Create/Read/Update/Delete set is commonly abbreviated **CRUD**.

### FastAPI
A modern Python web framework. You write normal Python functions and decorate
them (`@router.get(...)`) to turn them into endpoints. It automatically:
- validates incoming data,
- converts Python objects to JSON,
- generates interactive API docs at `/docs`.

### SQLAlchemy & ORM
**ORM** = Object-Relational Mapper. Instead of writing raw SQL like
`INSERT INTO users ...`, you work with Python objects (`User(...)`) and
SQLAlchemy generates the SQL for you. `models.py` defines the mapping between
the Python class `User` and the SQL table `users`.

### Pydantic schemas
Pydantic is the validation library FastAPI uses. The classes in `schemas.py`
describe the exact shape of JSON the API accepts and returns. If a client sends
an invalid email or a missing field, FastAPI rejects it automatically with a
clear error — you never write that checking code yourself.

> **Why both `models.py` and `schemas.py`?** They look similar but serve
> different layers. `models.py` is the **database** shape; `schemas.py` is the
> **API/JSON** shape. Keeping them separate means you can expose only certain
> fields, validate input differently from storage, etc.

### Database session
A *session* is a single "conversation" with the database — a unit of work that
you open, use, and close. `get_db()` in `database.py` opens one per request and
guarantees it closes afterwards (even on error). FastAPI's `Depends(get_db)`
injects it into each endpoint.

### CORS
**Cross-Origin Resource Sharing.** Browsers block a page from calling an API on
a different origin (different host/port) unless the API says it's allowed. Since
the frontend pages and the API run on different origins, `main.py` adds CORS
middleware that allows the requests. Without it, the browser would block the
`fetch()` calls.

### Tailwind CSS
A "utility-first" CSS framework. Instead of writing custom CSS, you compose tiny
classes directly in the HTML (`class="px-4 py-2 bg-indigo-500 rounded-lg"`).
We load it via the CDN `<script src="https://cdn.tailwindcss.com">`, so there is
no build step — great for a demo.

---

## 4. The data flow, step by step

Let's trace **"a user clicks Add on the dashboard"** all the way down and back:

1. **Browser:** The form's submit handler in `dashboard.html` builds a JSON
   object `{username, email, full_name}` and calls
   `fetch("http://localhost:8000/users", { method: "POST", body: ... })`.
2. **CORS check:** The browser first confirms the backend allows cross-origin
   requests (it does, thanks to the middleware in `main.py`).
3. **Routing:** FastAPI matches `POST /users` to the `create_user` function in
   `routers/users.py`.
4. **Validation:** FastAPI parses the JSON body into a `schemas.UserCreate`
   object. If anything is invalid (bad email, missing username), it returns a
   `422` error automatically and the function never runs.
5. **Business logic:** `create_user` checks for duplicate email/username, then
   calls `crud.create_user(db, user)`.
6. **Database write:** `crud.create_user` builds a `models.User` object,
   `db.add()` + `db.commit()` writes the row to PostgreSQL, `db.refresh()`
   reloads it to pick up the new `id` and timestamps.
7. **Response:** The returned `User` object is serialized using
   `schemas.UserOut` (so only the intended fields appear) and sent back as JSON
   with status `201 Created`.
8. **Browser update:** The JS sees the success response, shows a message, resets
   the form, and re-fetches `/users` and `/stats` to refresh the table and the
   counters.

Every other action (list, edit, delete) follows the same pattern with a
different method/URL.

---

## 5. Every API endpoint

Base URL when running locally: `http://localhost:8000`

| Method | Path | Body | Returns | Purpose |
|--------|------|------|---------|---------|
| `GET` | `/` | – | `{message}` | Health check |
| `POST` | `/users` | `UserCreate` | `UserOut` (201) | Create a user |
| `GET` | `/users` | – | `UserOut[]` | List all users (supports `?skip=&limit=`) |
| `GET` | `/users/{id}` | – | `UserOut` | Get one user (404 if missing) |
| `PUT` | `/users/{id}` | `UserUpdate` | `UserOut` | Update a user (partial allowed) |
| `DELETE` | `/users/{id}` | – | `{detail}` | Delete a user |
| `GET` | `/stats` | – | `Stats` | Total / active / inactive counts |

**Request body shapes** (from `schemas.py`):

```jsonc
// UserCreate (POST)
{
  "username": "jdoe",          // required, unique
  "email": "jdoe@example.com", // required, unique, must be a valid email
  "full_name": "Jane Doe",     // optional
  "is_active": true            // optional, defaults to true
}

// UserUpdate (PUT) — every field optional; send only what you change
{ "full_name": "Jane A. Doe", "is_active": false }
```

**Interactive docs:** once the server is running, open
`http://localhost:8000/docs`. FastAPI auto-generates a page where you can try
every endpoint in the browser. This is the easiest way to demo the API.

---

## 6. How to run it

### Prerequisites
- Python 3.9+
- A running PostgreSQL server and a database (e.g. `basicapi`)

### Step 1 — Create the database
Using `psql` or any client:

```sql
CREATE DATABASE basicapi;
```

### Step 2 — Configure the connection
```bash
cd BasicAPIStructure/backend
cp .env.example .env
# Edit .env and set DATABASE_URL to your real credentials, e.g.
# DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/basicapi
```

### Step 3 — Install dependencies (a virtual environment is recommended)
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 4 — Start the backend
```bash
uvicorn main:app --reload
```
- `main:app` means "in `main.py`, use the variable `app`".
- `--reload` restarts the server automatically when you edit code.
- On startup, `models.Base.metadata.create_all` creates the `users` table if it
  doesn't exist — so you don't have to create the table manually.

The API is now at `http://localhost:8000` (docs at `/docs`).

### Step 5 — Open the frontend
Just open the HTML files in your browser:
```bash
# from the project root
open frontend/index.html        # macOS
# or xdg-open frontend/index.html on Linux, or double-click the file
```
Click **Sign In** (no password needed) to reach the dashboard, then add users.

> **Tip:** opening the file directly works because the JS calls
> `http://localhost:8000` and CORS is open. If you prefer, you can serve the
> folder with `python -m http.server` and visit it via `http://localhost:8000`-
> style URL on another port.

---

## 7. How to test it

**With the dashboard:** add a few users, edit one, delete one, and watch the
stat cards update.

**With `curl`:**
```bash
# Create
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"username":"jdoe","email":"jdoe@example.com","full_name":"Jane Doe"}'

# List
curl http://localhost:8000/users

# Update (id 1)
curl -X PUT http://localhost:8000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"is_active": false}'

# Stats
curl http://localhost:8000/stats

# Delete (id 1)
curl -X DELETE http://localhost:8000/users/1
```

**With the docs UI:** go to `http://localhost:8000/docs` and click
"Try it out" on any endpoint.

---

## 8. FAQ / talking points

**Q: Where is the data actually stored?**
In the PostgreSQL `users` table. The Python app holds nothing permanently in
memory — restart it and all the data is still there.

**Q: How does the frontend talk to the backend?**
The dashboard's JavaScript uses the browser `fetch()` API to send HTTP requests
(GET/POST/PUT/DELETE) with JSON bodies to `http://localhost:8000`. The backend
responds with JSON, which the JS renders into the table and stat cards.

**Q: What does each HTTP method do here?**
`POST` creates, `GET` reads, `PUT` updates, `DELETE` removes. This is the
standard REST/CRUD mapping.

**Q: Why is there no login security?**
By design — this project focuses on CRUD and a clean UI. The login page is a
visual placeholder. To make it real you'd add password hashing (e.g. bcrypt)
and token-based auth (e.g. JWT) and protect the endpoints with a dependency.

**Q: What is the role of Pydantic vs SQLAlchemy?**
SQLAlchemy (`models.py`) maps Python objects to database rows. Pydantic
(`schemas.py`) validates and shapes the JSON that enters and leaves the API.
They sit on opposite ends of the request: JSON → Pydantic → Python logic →
SQLAlchemy → database, and back.

**Q: How would I add a new field, like `phone`?**
1. Add a `phone` column in `models.py`.
2. Add `phone` to the relevant schemas in `schemas.py`.
3. (Optionally) add an input for it in `dashboard.html`.
Because the table is auto-created, for a quick demo you can drop/recreate the
table; for real apps you'd use a migration tool like **Alembic**.

**Q: Could I swap PostgreSQL for another database?**
Yes — change `DATABASE_URL` in `.env` and install the matching driver. The rest
of the code is database-agnostic thanks to SQLAlchemy.

**Q: What is CORS and why is it here?**
It's the browser security rule that controls cross-origin requests. We enable it
in `main.py` so the frontend pages are allowed to call the API.
