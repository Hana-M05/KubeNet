# KubeNet Task Manager

Minimal three-tier app used as a base for Docker and Kubernetes networking exercises.

| Tier | Tech | Port | Responsibility |
|---|---|---|---|
| frontend | Nginx + static HTML/CSS/JS | 80 (host 8080) | UI; calls the backend REST API from the browser |
| backend | FastAPI + SQLAlchemy | 8000 | REST API, talks to PostgreSQL |
| database | PostgreSQL 16 (official image) | 5432 | Stores the `tasks` table |

## Run with Docker Compose

```bash
cp .env.example .env        # edit DB_PASSWORD if you like
docker compose up --build
```

- UI: http://localhost:8080
- API docs: http://localhost:8000/docs

Stop: `docker compose down` (add `-v` to also delete the database volume).

## Build images individually

```bash
docker build -t kubenet-backend:1.0.0  ./backend
docker build -t kubenet-frontend:1.0.0 ./frontend
```

## Configuration (environment variables)

**Backend**: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` (the host is always a name, never an IP; e.g. `postgres` in Compose, `postgres.database.svc.cluster.local` in Kubernetes). Optional: `APP_VERSION` (default `1.0.0`), `CORS_ORIGINS` (default `*`, comma-separated).

**Frontend**: `API_URL`. At container start, `docker-entrypoint.sh` writes it into `config.js`, which `app.js` reads. The URL is called by the **browser**, not by the Nginx container, so it must be reachable from the user's machine (Compose: `http://localhost:8000`; Kubernetes: an Ingress/NodePort URL).

**Database**: the Postgres image reads `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (Compose maps them from `DB_*`).

## Database initialisation

The backend runs `CREATE TABLE IF NOT EXISTS tasks (id, title, created_at)` through SQLAlchemy on startup and retries for ~30 s if PostgreSQL is not up yet. No SQL scripts needed.

## API

`GET /health` (liveness, no DB) · `GET /health/db` (DB reachability) · `GET /version` · `GET /tasks` · `POST /tasks` `{"title": "..."}` · `DELETE /tasks/{id}`

If the DB is unreachable, DB-backed endpoints return `503`.

## Mapping to Kubernetes (later)

- frontend / backend → one Deployment + Service each
- postgres → StatefulSet or Deployment + PVC + Service (e.g. in a `database` namespace)
- `DB_*` → ConfigMap/Secret; `DB_HOST` → the Postgres Service DNS name
- `API_URL` → Ingress or NodePort URL of the backend
- `/health` → liveness probe, `/health/db` → readiness probe
- Then practice: DNS lookups, Ingress routing, NetworkPolicies (frontend ↔ backend ↔ db), multi-node pod traffic
