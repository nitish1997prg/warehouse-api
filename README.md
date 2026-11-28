
# Warehouse Management System — API

Django REST Framework backend for the Warehouse Management System.

## Technology Stack

- Python 3.14.7
- Django
- Django REST Framework
- SQLite for local evaluation
- SimpleJWT for authentication

## Requirements

- Python: 3.14.7
- pip

## Setup

### 1. Clone the repository

git clone https://github.com/nitish1997prg/warehouse-api

cd warehouse-api

### 2. Create a virtual environment

python -m venv .venv

Activate on Windows:

.\.venv\Scripts\Activate.ps1

### 3. Install dependencies

python -m pip install -r requirements.txt

### 4. Configure environment variables

Copy .env.example to .env.

Configure:

- DJANGO_SECRET_KEY
- DJANGO_DEBUG
- DJANGO_ALLOWED_HOSTS
- SQLITE_PATH
- CORS_ALLOWED_ORIGINS

### 5. Apply database migrations

python manage.py migrate --noinput

### 6. Seed demonstration data

Set these six environment variables:

- EVAL_ADMIN_USERNAME
- EVAL_ADMIN_PASSWORD
- EVAL_AUDITOR_USERNAME
- EVAL_AUDITOR_PASSWORD
- EVAL_TECHNICIAN_USERNAME
- EVAL_TECHNICIAN_PASSWORD

Then run:

python manage.py seed_demo

The command creates or updates the three demonstration accounts,
warehouse locations, sample pallets, shuttle and occupancy history.

The command is designed to be repeatable.

### 7. Start the development server

python manage.py runserver 127.0.0.1:8000 --noreload

API base URL:

http://127.0.0.1:8000

Health endpoint:

http://127.0.0.1:8000/health/

## Main API Endpoints

### Authentication

POST /api/auth/token/
POST /api/auth/token/refresh/
GET  /api/me/

### Warehouse

GET  /api/locations/
GET  /api/locations/{code}/
GET  /api/pallets/{id}/
POST /api/pallets/load/
POST /api/locations/{code}/unload/

### Shuttle

GET /api/shuttle/

### Dashboard

GET /api/dashboard/summary/
GET /api/dashboard/history/

### User Administration

GET    /api/users/
POST   /api/users/
PATCH  /api/users/{id}/
DELETE /api/users/{id}/
POST   /api/users/{id}/set-password/

## Roles

- ADMIN: Full application access.
- AUDITOR: Read-only warehouse inspection and dashboard access.
- TECHNICIAN: Warehouse loading and unloading operations.

Permissions are enforced by the backend.

## Database Configuration

Local evaluation uses SQLite.

The database file path is controlled by SQLITE_PATH.
The default path is db.sqlite3 in the backend project directory.

The hosted deployment will use a persistent relational database.
Document the actual hosted provider and configuration here
once deployment is completed.

## Evaluation

The evaluator should be able to run:

python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:<port> --noreload

The unauthenticated readiness endpoint is:

GET /health/

See evaluation.json for evaluation setup configuration.
