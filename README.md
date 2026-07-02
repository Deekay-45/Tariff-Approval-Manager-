# Tariff Approval Manager

An enterprise-grade, full-stack logistics application for managing contract-based freight tariffs. Built with Clean Architecture principles, strict role-based access control, and complex business rule validation.

---

## 🚀 Tech Stack

### Backend
- **Python 3.12+** / **FastAPI**
- **SQLAlchemy 2.0** (ORM) / **Alembic** (Migrations)
- **SQLite** (WAL mode enabled, foreign key enforcement)
- **Pydantic v2** (Data validation & serialization)
- **Pytest** (Integration test suite)
- **JWT HS256** (Claims-based authentication)

### Frontend
- **React 19** / **TypeScript**
- **Vite** (Build system)
- **Tailwind CSS** (Styling theme variables)
- **TanStack Query** (Server state management)
- **React Hook Form** / **Zod** (Validation)
- **Recharts** (Visual dashboard metrics)
- **Sonner** (Toast notifications)

---

## 🛠️ Quick Start Guide

### 1. Backend Setup & Run

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   source .venv/bin/activate # macOS/Linux
   pip install -r requirements.txt
   ```

3. Configure environment variables (a default `.env` is initialized automatically, or copy `.env.example`):
   ```bash
   cp .env.example .env
   ```

4. Start the FastAPI server (Alembic migrations and database seeding run automatically on boot):
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   *The interactive API docs will be available at [http://localhost:8000/docs](http://localhost:8000/docs).*

---

### 2. Frontend Setup & Run

1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```

2. Install packages (using legacy peer deps to bypass React 19 day-picker warnings):
   ```bash
   npm install --legacy-peer-deps
   ```

3. Run the development server (configured to proxy requests to `http://localhost:8000`):
   ```bash
   npm run dev
   ```
   *Open [http://localhost:5173](http://localhost:5173) in your browser.*

---

## 👥 Seed Accounts & Roles

On first startup, the database is seeded with the following accounts (default password is `Password123!`):

| Email | Role | Permissions |
|:---|:---:|:---|
| `creator@example.com` | **CREATOR** | Can create, edit, submit, and delete draft/rejected tariffs. Blocked from approval actions. |
| `approver@example.com` | **APPROVER** | Access to Dashboard. Can approve or reject pending tariffs. Blocked from self-approving. |
| `viewer@example.com` | **VIEWER** | Read-only. Can view contracts and APPROVED tariffs. Restricted from accessing draft/pending/rejected rows. |

---

## 📐 Clean Architecture Design

The backend conforms strictly to **Domain-Driven Design (DDD)** and **Clean Architecture**:

- **Router Layer** (`app/routers/`): Coordinate HTTP request/response payloads, validate models using Pydantic, and delegate to services.
- **Service Layer** (`app/services/`): The sole owner of all domain business logic and workflow state transitions. Zero database calls occur here.
- **Repository Layer** (`app/repositories/`): Abstract data access. Employs focused SQL queries using SQLAlchemy 2.0.
- **Data Models** (`app/models/`): SQLAlchemy Declarative ORM models representing the SQLite database schema.

---

## 🔒 Automated Test Suite

A comprehensive test suite containing **17 integration tests** covers contract periods, inclusive overlaps, self-approval prevention, and RBAC endpoints.

To run the backend tests:
```bash
cd backend
.venv\Scripts\pytest -v
```
All tests run against an isolated in-memory SQLite database (`sqlite://`) with rolling transactions.
