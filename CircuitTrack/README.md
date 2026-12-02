# CircuitTrack

CircuitTrack is a relational electronics-repair management system for small repair shops. It connects customers, devices, repair jobs, technicians, diagnostic work, parts, inventory, suppliers, and supplier quotes in one browser-based application.

## Included functionality

- Customer registration and repair-history search
- Device registration and complete device service history
- Repair intake, status changes, technician assignments, diagnostic logs, and parts usage
- Transactional inventory deduction with historical repair pricing
- Part creation, editing, protected deletion, suppliers, and supplier quotes
- Dashboard status counts and completed-repair cost statistics
- Technician workload, repair search, customer-history, and low-stock reports
- PostgreSQL initialization script containing all 12 tables, constraints, relationships, credentials, and sample data

## Technology and intended operating system

The application is tested on Windows 11 with Python 3.14 and Node.js 24. It also uses standard cross-platform Python and Node tools and can run on current macOS or Linux releases.

- React 18 and Vite 6
- FastAPI and Pydantic
- SQLAlchemy 2
- PostgreSQL 16+ for the submitted relational database
- SQLite for an optional zero-configuration local demonstration

## Quick installation on Windows

Install Python 3.11 or newer and Node.js 20 or newer. From this folder, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

To include the automated-test dependencies:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -DevelopmentTools
```

The installer creates `backend\.venv`, installs the backend and frontend dependencies, creates the local demo database, and verifies the production frontend build.

## Start with the local demo database

Open two PowerShell windows.

Backend:

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). SQLite is used automatically and the fictional demonstration records are inserted only when the database is empty.

## PostgreSQL setup from the submitted SQL file

The standalone `backend\database.sql` is the authoritative Phase III database setup deliverable.

1. Install PostgreSQL 16 or newer.
2. Create an empty database:

   ```powershell
   createdb -U postgres circuittrack
   ```

3. Run the complete setup file as a PostgreSQL administrator:

   ```powershell
   psql -U postgres -d circuittrack -f backend\database.sql
   ```

4. Copy `.env.example` to `.env`, select the PostgreSQL `DATABASE_URL`, and set `AUTO_SEED=false`.
5. Set those variables in the terminal before starting the backend, or load them with the hosting platform.

The SQL script creates this demonstration database credential:

- Role: `circuittrack_app`
- Password: `CircuitTrack_ChangeMe_2026!`

This password exists only to make the academic submission reproducible. Change it before a real deployment. The application has no end-user login screen; the credential is the least-privilege database role used by the backend.

## Automated verification

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm ci
npm run build
```

The API test suite uses an isolated temporary SQLite database and covers creation, validation, search, joins, aggregations, inventory transactions, diagnostic work, status changes, supplier quotes, protected deletion, and reports.

## Important files

- `backend\database.sql` - complete PostgreSQL schema, credentials, constraints, and sample data
- `backend\app\models.py` - matching SQLAlchemy ORM schema
- `backend\app\main.py` - API, validation, transactions, joins, and aggregate reports
- `backend\tests\test_api.py` - automated end-to-end API tests
- `frontend\src\App.jsx` - integrated user interface
- `DEMO_WALKTHROUGH.md` - suggested in-class demonstration sequence

## Production deployment

The included Dockerfile builds the React frontend and serves it from FastAPI. See `DEPLOY.md` for Render deployment details. In production, set `DATABASE_URL` to a PostgreSQL connection string, set `AUTO_SEED=false` after initialization, and never commit real credentials.
