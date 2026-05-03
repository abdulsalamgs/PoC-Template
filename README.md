# PoC/MVP Kickstarter

A production-flavored PoC/MVP starter template. FastAPI backend with SQLite and JWT authentication, admin-managed user provisioning, and a React + Tailwind CSS frontend. Everything runs end-to-end via a single `docker compose up` from a clean clone.

---

## Stack

- **Python** 3.12
- **FastAPI** ≥ 0.115 with async SQLAlchemy 2.0, aiosqlite, Alembic
- **Auth**: JWT (HS256, 30-day tokens), `python-jose`, `passlib[bcrypt]`
- **Node** 20 LTS
- **Frontend**: Vite 5 + React 18 (JavaScript) + Tailwind CSS 3
- **Tooling**: `uv` (Python), `npm` (Node), Ruff, Prettier, ESLint

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Compose v2)
- Git

> Optional for local dev outside containers: Python 3.12, Node 20.

---

## Quick Start

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```

Open **http://localhost:5173** in your browser.

**Default admin credentials**: `admin@example.com` / `admin123`

---

## Architecture

```
┌─────────────────────────────────────┐
│            Docker Compose           │
│                                     │
│  ┌──────────────┐  ┌─────────────┐  │
│  │   frontend   │  │   backend   │  │
│  │  (Node 20)   │  │  (Python)   │  │
│  │  port 5173   │  │  port 8000  │  │
│  └──────┬───────┘  └──────┬──────┘  │
│         │  HTTP requests  │         │
│         └────────────────►│         │
│                           │         │
│                    ┌──────┴──────┐  │
│                    │ backend_data│  │
│                    │  (volume)   │  │
│                    │  app.db     │  │
│                    └─────────────┘  │
└─────────────────────────────────────┘
```

---

## Auth Model & the Password-Claim Risk

Admins create users by email only — no initial password. The very first login attempt for that user sets their password. **This means anyone who learns the email address before the legitimate user can claim the account.** This template accepts that risk for PoC speed. For production, replace the `/auth/login` claim path with a one-time invite-token endpoint.

---

## API Reference

OpenAPI docs available at **http://localhost:8000/docs** (no auth required).

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/health` | None | Health check |
| POST | `/api/v1/auth/login` | None | Login / password claim |
| GET | `/api/v1/auth/me` | Bearer | Current user |
| POST | `/api/v1/auth/change-password` | Bearer | Change password |
| POST | `/api/v1/admin/users` | Admin | Create user |
| GET | `/api/v1/admin/users` | Admin | List all users |
| DELETE | `/api/v1/admin/users/{id}` | Admin | Delete user |

---

## Frontend Routes

| Route | Auth Required | Description |
|-------|--------------|-------------|
| `/login` | No | Sign-in page |
| `/dashboard` | Yes | User profile + admin tools |
| `/*` | — | Redirects to `/dashboard` |

---

## Running Tests

```bash
docker compose exec backend uv run pytest -v
```

Or from outside the container (requires local Python + uv):

```bash
cd backend
uv run pytest -v
```

---

## Migrations

Alembic migrations run automatically on container start via `entrypoint.sh`.

To create a new migration after changing a model:

```bash
docker compose exec backend uv run alembic revision --autogenerate -m "describe your change"
```

The generated file lands in `backend/alembic/versions/`. Commit it; it will be applied on the next container start.

---

## Out of Scope

- Refresh tokens
- Password reset / forgot password flow
- Email sending (SMTP)
- User profile editing (PATCH)
- Pagination, filtering, search on any endpoint
- Roles beyond `is_admin` boolean
- Audit log
- Frontend tests
- Production Dockerfile / multi-stage builds
- CI configuration
- Rate limiting
- Pre-commit hooks

---

## License

MIT
