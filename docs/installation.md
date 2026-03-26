# Installation Guide

Step-by-step guide to run AstroMap locally for development.

---

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.13+ (Back-End), 3.12+ (AstroMap-API) | Backend runtime |
| Node.js | 18+ | Frontend runtime |
| Yarn | 1.x | Frontend package manager |
| [uv](https://docs.astral.sh/uv/) | Latest | Python package manager |
| Docker + Docker Compose | Latest | AstroMap-API infrastructure |
| NASA API Key | — | [Get one here](https://api.nasa.gov/) |

---

## 1. Back-End (Django)

### Install dependencies

```bash
cd AstroMap/Back-End/SRC
uv sync
```

### Configure environment variables

Create a `.env` file in `AstroMap/Back-End/SRC/`:

```env
# AstroMap-API server address (Processing Server)
IP-Server=localhost

# Database (only needed for production — dev uses SQLite)
DB-Name=astromap
DB-User=astro
DB-Password=your_password
DB-Host=localhost
DB-Port=5432

# NASA API
NASA_API_KEY=your_nasa_api_key

# Email (SMTP — required for user registration)
EMAIL_USER=your_email@example.com
EMAIL_PASSWORD=your_email_password

# Django secret key
SECRET_KEY=your-secret-key-here
```

### Run database migrations

```bash
uv run python manage.py migrate --settings=sagittarius.settings.dev
```

### Create a superuser (optional)

```bash
uv run python manage.py createsuperuser --settings=sagittarius.settings.dev
```

### Start the server

```bash
uv run python manage.py runserver --settings=sagittarius.settings.dev
```

The API runs at **http://localhost:8000/api/v1.0/**.

### Verify it works

```bash
# Should return the DRF browsable API or JSON
curl http://localhost:8000/api/v1.0/nasa/apod/
```

---

## 2. Front-End (Vue 3)

### Install dependencies

```bash
cd AstroMap/Front-End/SRC/astromap
yarn install
```

### Configure the API URL

Edit `.env` in `AstroMap/Front-End/SRC/astromap/`:

```env
VUE_APP_ASTROMAP_URL="http://127.0.0.1:8000/api/v1.0/"
```

> **Note**: Also update the `axios.defaults.baseURL` in `src/main.ts` if it differs from the `.env` value. In the current codebase, `main.ts` hardcodes `https://astromap.app/api/v1.0/` — change this to `http://127.0.0.1:8000/api/v1.0/` for local development.

### Start the development server

```bash
yarn dev
```

The app runs at **http://localhost:8080/**.

### Available scripts

| Command | Description |
|---------|-------------|
| `yarn dev` | Start development server with HMR |
| `yarn build` | Build for production (output in `dist/`) |
| `yarn serve` | Preview the production build |

---

## 3. AstroMap-API (Processing Server)

### Option A: Docker Compose (recommended)

This starts all services: FastAPI, MySQL, Redis, Celery, and Nginx.

```bash
cd AstroMap-API
```

Create a `.env` file:

```env
# Database
db_name=AstroMap
db_user=Astro
db_password=your_password
db_host=mysql
db_port=3306

# Cloudflare R2 (S3-compatible storage)
endpoint_cloudflare=https://your-account.r2.cloudflarestorage.com
aws_access_key=your_access_key
aws_secret_key=your_secret_key
bucket_name=astromap
bucket_region=us-east-1
url_bucket=https://your-public-bucket-url

# TinyGS (satellite data)
url_api_tinygs=https://api.tinygs.com/v1/satellite/
url_tle_tinygs=https://api.tinygs.com/v1/tinygs_supported.txt
```

Start the services:

```bash
docker compose up -d
```

Check the logs:

```bash
docker compose logs -f app
docker compose logs -f celery
```

The API runs at **http://localhost:80/** (through Nginx) or **http://localhost:8000/** (direct).

### Option B: Local development (without Docker)

You need MySQL and Redis running separately.

```bash
cd AstroMap-API

# Install dependencies
uv sync

# Start the API server
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# In a separate terminal — start Celery worker
uv run celery -A Celery.celery_app worker --loglevel=info

# (Optional) Start Celery Beat for scheduled tasks
uv run celery -A Celery.beat beat --loglevel=info
```

### Verify it works

```bash
curl http://localhost:8000/health
# Expected: {"status": "OK"}

curl http://localhost:8000/satellites/tle
# Expected: list of satellites (may take a moment on first call)
```

---

## Running All Three Together

### Quick start order

1. Start **AstroMap-API** first (Docker Compose or local)
2. Set `IP-Server` in Back-End `.env` to the AstroMap-API address
3. Start **Back-End** (Django)
4. Set `VUE_APP_ASTROMAP_URL` in Front-End `.env` to the Back-End address
5. Start **Front-End** (Vue)

### Development architecture

```
http://localhost:8080  →  Front-End (Vue 3)
         ↓
http://localhost:8000  →  Back-End (Django)
         ↓
http://localhost:80     →  AstroMap-API (FastAPI via Docker)
```

### Component independence

Each component can run and be tested independently:

| Component | Can run standalone? | Dependencies |
|-----------|-------------------|--------------|
| Front-End | Yes | Needs Back-End for API calls |
| Back-End | Yes | Needs AstroMap-API only for skymap/satellite features. Auth and NASA APOD work standalone |
| AstroMap-API | Yes | Self-contained with Docker Compose |

---

## Running Tests

### Back-End

```bash
cd AstroMap/Back-End/SRC
uv run python manage.py test --settings=sagittarius.settings.dev
```

### AstroMap-API

```bash
cd AstroMap-API
uv run pytest

# With coverage
uv run pytest --cov=src
```

### Linting

```bash
# Back-End
cd AstroMap/Back-End/SRC
uv run ruff check .

# AstroMap-API
cd AstroMap-API
uv run ruff check .

# Front-End
cd AstroMap/Front-End/SRC/astromap
yarn lint
```

---

## Troubleshooting

### Back-End: `IP-Server` connection refused

The Back-End can't reach AstroMap-API. Check:
- AstroMap-API is running
- `IP-Server` in `.env` matches the AstroMap-API address
- If using Docker, use the host machine IP (not `localhost` if Back-End runs outside Docker)

### Front-End: CORS errors

The Back-End must allow the Front-End origin. In `sagittarius/settings/dev.py`, add your Front-End URL to `CORS_ALLOWED_ORIGINS`:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://localhost:5173",  # if Vite uses a different port
]
```

### AstroMap-API: MySQL connection error in Docker

Wait for MySQL health check to pass before the app starts. Check:

```bash
docker compose ps   # MySQL should show "healthy"
docker compose logs mysql
```

### Skymap generation fails

Ensure the `Data/SkyfieldFiles/` directory contains:
- `de421.bsp` (ephemeris file — auto-downloads on first run)
- `hip_main.dat` (Hipparcos star catalog)

These files are ~200MB total and are downloaded automatically by Skyfield on first use.
