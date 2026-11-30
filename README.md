# Warehouse Management System — API

Django REST Framework backend for the Warehouse Management System.

The API manages authentication, role-based access control, warehouse locations, pallet operations, shuttle information, dashboard statistics and user administration.

## Technology Stack

- Python 3.14.7
- Django
- Django REST Framework
- Django REST Framework SimpleJWT
- SQLite for local development and evaluation
- PostgreSQL for hosted production data
- Psycopg 3
- Gunicorn for production serving
- Render for API hosting
- Neon for managed PostgreSQL hosting

## Requirements

- Python 3.14.7
- pip

## Local Development Setup

### 1. Clone the repository

```bash
git clone https://github.com/nitish1997prg/warehouse-api.git

cd warehouse-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the local development settings:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django development secret key |
| `DEBUG` | Django debug mode |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `SQLITE_PATH` | SQLite database file path |
| `CORS_ALLOWED_ORIGINS` | Permitted frontend origins |

The `.env` file is for local development and must not be committed.

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Seed demonstration data

Set these six environment variables with local demonstration credentials:

- `EVAL_ADMIN_USERNAME`
- `EVAL_ADMIN_PASSWORD`
- `EVAL_AUDITOR_USERNAME`
- `EVAL_AUDITOR_PASSWORD`
- `EVAL_TECHNICIAN_USERNAME`
- `EVAL_TECHNICIAN_PASSWORD`

Then run:

```bash
python manage.py seed_demo
```

The command creates or updates the three demonstration accounts, warehouse locations, sample pallets, shuttle and occupancy history.

The command is designed to be repeatable and avoids unnecessarily duplicating existing demonstration data.

### 7. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

API base URL:

`http://127.0.0.1:8000`

Health endpoint:

`http://127.0.0.1:8000/health/`

## Main API Endpoints

### Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/token/` | Obtain JWT tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/me/` | Retrieve authenticated user details |

### Warehouse

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/locations/` | Retrieve warehouse locations |
| GET | `/api/locations/{code}/` | Retrieve location details |
| GET | `/api/pallets/{id}/` | Retrieve pallet details |
| POST | `/api/pallets/load/` | Load a pallet |
| POST | `/api/locations/{code}/unload/` | Unload a pallet |

### Shuttle

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/shuttle/` | Retrieve shuttle information |

### Dashboard

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard/summary/` | Retrieve current warehouse statistics |
| GET | `/api/dashboard/history/` | Retrieve historical occupancy data |

### User Administration

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/users/` | List users |
| POST | `/api/users/` | Create a user |
| PATCH | `/api/users/{id}/` | Update user details or role |
| DELETE | `/api/users/{id}/` | Deactivate user access |
| POST | `/api/users/{id}/set-password/` | Set or reset a user's password |

## Roles and Permissions

The backend supports three roles:

- **ADMIN:** Full application access, including user administration and stock operations.
- **AUDITOR:** Read-only warehouse inspection and dashboard access.
- **TECHNICIAN:** Warehouse loading and unloading operations.

All roles can view warehouse locations, pallet information and shuttle status.

Permissions are enforced by the backend independently of frontend navigation and visibility.

## Database Configuration

The application supports SQLite for local development and evaluation, and PostgreSQL for hosted production deployment.

### SQLite — Local Development and Evaluation

The SQLite database file path is controlled by:

`SQLITE_PATH`

When no `DATABASE_URL` is configured, Django uses SQLite.

### PostgreSQL — Hosted Deployment

The hosted application uses Neon PostgreSQL.

The database connection is configured using:

`DATABASE_URL`

The application uses `dj-database-url` to parse the connection URL and Psycopg 3 as the PostgreSQL driver.

For hosted deployment, the database is managed independently of the Render application filesystem. This ensures warehouse and user data remain persistent across backend service restarts and deployments.

The SQLite and PostgreSQL environments share the application's Django models and migrations.

## Hosted Deployment

The production application is deployed using:

| Component | Provider |
|---|---|
| Backend API | [Render](https://render.com/) |
| Relational database | [Neon](https://neon.com/) |

**Production API:**

[https://warehouse-management-api-tfqn.onrender.com](https://warehouse-management-api-tfqn.onrender.com)

**Health endpoint:**

[https://warehouse-management-api-tfqn.onrender.com/health/](https://warehouse-management-api-tfqn.onrender.com/health/)

The hosted API is served using Gunicorn:

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

The Render service uses environment variables for its production configuration, including:

- `SECRET_KEY`
- `DEBUG=False`
- `DATABASE_URL`
- `DJANGO_ALLOWED_HOSTS`
- `CORS_ALLOWED_ORIGINS`
- The six `EVAL_*` demonstration account variables.

Actual passwords and secret values are configured through the hosting provider and are intentionally excluded from this repository.

Render's free service may sleep after inactivity, resulting in cold starts. Persistent application data is stored in Neon rather than on the Render service filesystem.

## Evaluation Setup

The evaluator should be able to run the following commands from the API repository root:

```bash
python manage.py migrate --noinput

python manage.py seed_demo

python manage.py runserver 127.0.0.1:<port> --noreload
```

The evaluation setup reads demonstration account credentials through the six `EVAL_*` environment variables.

The unauthenticated readiness endpoint is:

`GET /health/`

See [`evaluation.json`](./evaluation.json) for evaluation setup configuration.

The backend supports the evaluator-provided `SQLITE_PATH` database configuration for isolated local evaluation.

## Related Documentation

- [Frontend repository](https://github.com/nitish1997prg/warehouse-ui)
- [Frontend README and project documentation](https://github.com/nitish1997prg/warehouse-ui)
- [Production frontend](https://warehouse-management-ui-fawn.vercel.app/)
