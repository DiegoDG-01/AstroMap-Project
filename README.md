<p align="center">
  <img src="docs/Logo.png" alt="AstroMap Project Logo" width="180">
</p>

<h1 align="center">AstroMap Project</h1>

<p align="center">
  <em>Generate personalized star maps, explore NASA's APOD, and track satellites in real time.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-AGPL--3.0-blue.svg" alt="License">
  <img src="https://img.shields.io/badge/Vue-3-42b883?logo=vue.js&logoColor=white" alt="Vue 3">
  <img src="https://img.shields.io/badge/Django-5.2-0c4b33?logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Docker-ready-2496ed?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/open%20source-%E2%9D%A4-ff69b4" alt="Open Source">
</p>

---

AstroMap is an open-source astronomy web application that lets users create personalized star maps, explore NASA's Astronomy Picture of the Day (APOD), and track satellites in real time.

The project follows a distributed architecture where computationally intensive tasks — such as astronomical calculations and image rendering — run on a dedicated processing server, keeping the main application responsive.

---

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Features

- **Star Map Generation** — Select a location on an interactive map, pick a date and time, customize colors and styles, and receive a high-resolution PNG of the night sky at that exact moment and place.
- **Star Map Album** — Save, browse, and manage your collection of generated star maps.
- **NASA APOD** — View NASA's Astronomy Picture of the Day with descriptions, cached for 24 hours.
- **Satellite Tracking** — Browse a catalog of satellites with TLE (Two-Line Element) data and visualize their real-time positions on a 3D globe.
- **User Accounts** — Registration with email verification, JWT-based authentication, and password recovery.

---

## Architecture

AstroMap is split into three components that communicate over HTTP:

```mermaid
graph LR
    Browser["User Browser"]

    subgraph MainServer["Main Server"]
        direction LR
        Nginx["Nginx<br/>(80/443)"]
        Vue["Vue 3 SPA<br/>(Static Files)"]
        Gunicorn["Gunicorn"]
        Django["Back-End<br/>Django REST Framework"]
        PostgreSQL[("PostgreSQL")]
    end

    subgraph ExternalServices["External Services"]
        direction TB
        NASA["NASA APOD API"]
        SMTP["SMTP<br/>(Email)"]
    end

    subgraph ProcessingServer["Processing Server"]
        direction LR
        FastAPI["AstroMap-API<br/>FastAPI"]
        Celery["Celery Worker"]
        MySQL[("MySQL")]
        Redis[("Redis")]
        R2["Cloudflare R2<br/>(Storage)"]
    end

    Browser -->|HTTPS| Nginx
    Nginx -->|Static Files| Vue
    Nginx -->|Reverse Proxy| Gunicorn
    Gunicorn --> Django
    Django --> PostgreSQL
    Django -->|HTTP| NASA
    Django -->|SMTP/TLS| SMTP
    Django -->|HTTP| FastAPI
    FastAPI --> MySQL
    FastAPI --> Redis
    FastAPI --> Celery
    Celery --> MySQL
    Celery --> R2
    Redis --> Celery
```

### Star Map Generation Flow

```mermaid
sequenceDiagram
    actor User
    participant FE as Front-End (Vue)
    participant BE as Back-End (Django)
    participant API as AstroMap-API (FastAPI)
    participant CL as Celery Worker
    participant R2 as Cloudflare R2

    User->>FE: Select location, date, design
    FE->>BE: POST /api/v1.0/skymaps/
    BE->>API: POST /skymap/create
    API->>API: Save map (status: in_progress)
    API->>CL: Queue generation task
    API-->>BE: {map_uid, status: in_progress}
    BE-->>FE: {map_uid, status: in_progress}

    CL->>CL: Astronomical calculations (Skyfield)
    CL->>CL: Render star chart (Matplotlib + Pillow)
    CL->>R2: Upload PNG (300 DPI)
    CL->>API: Update status: completed + URL

    loop Polling
        FE->>BE: GET /api/v1.0/skymaps/{id}/
        BE->>API: GET /skymap/check_status/{map_uid}
        API-->>BE: {status, url}
        BE-->>FE: {status, url}
    end

    FE->>User: Display generated star map
```

### Why three components?

| Component | Role | Why it's separate |
|-----------|------|-------------------|
| **Front-End** | Vue 3 SPA served as static files | Decoupled UI allows independent deployment and CDN caching |
| **Back-End** | Django REST API handling auth, CRUD, and orchestration | Central hub for user management and data persistence |
| **AstroMap-API** | FastAPI service for heavy computation | Star map rendering (astronomical calculations, image composition at 300 DPI) is CPU-intensive; isolating it allows independent scaling on a more powerful server |

---

## Tech Stack

### Front-End
| Technology | Purpose |
|-----------|---------|
| Vue 3 + TypeScript | UI framework |
| Vite | Build tool |
| Pinia | State management |
| Axios | HTTP client |
| Leaflet | Interactive maps for location selection |
| CesiumJS | 3D globe for satellite visualization |
| satellite.js | Real-time satellite position calculation |
| Bootstrap 5 | Styling |

### Back-End
| Technology | Purpose |
|-----------|---------|
| Django 5.2 | Web framework |
| Django REST Framework | REST API |
| SimpleJWT | JWT authentication |
| Djoser | User management endpoints |
| PostgreSQL | Production database |
| SQLite | Development database |
| httpx | Async HTTP client for service communication |

### AstroMap-API (Processing Server)
| Technology | Purpose |
|-----------|---------|
| FastAPI | API framework |
| Celery + Redis | Async task queue for background processing |
| Skyfield | Astronomical calculations (star positions) |
| Matplotlib + Pillow | Star chart rendering and image composition |
| Peewee | ORM (MySQL) |
| boto3 | Cloudflare R2 / S3 cloud storage |
| geopy | Geolocation (coordinates from place names) |
| Docker Compose | Container orchestration |

---

## Project Structure

```
AstroMap Proyect/
├── AstroMap/
│   ├── Back-End/
│   │   └── SRC/
│   │       ├── sagittarius/          # Django project (settings, urls, wsgi)
│   │       │   └── settings/
│   │       │       ├── base.py       # Shared settings
│   │       │       ├── dev.py        # Development (SQLite, DEBUG=True)
│   │       │       └── production.py # Production (PostgreSQL, DEBUG=False)
│   │       ├── accounts/             # User model, auth endpoints
│   │       ├── skymaps/              # Star map CRUD, schema validation
│   │       ├── satellites/           # Satellite data proxy
│   │       ├── nasa/                 # NASA APOD integration
│   │       └── core/                 # Email templates and utilities
│   ├── Front-End/
│   │   └── SRC/astromap/
│   │       └── src/
│   │           ├── views/            # Page components (Skymap, Album, APOD, Satellites)
│   │           ├── components/       # Reusable UI components
│   │           ├── router/           # Vue Router configuration
│   │           ├── store/            # Pinia auth store
│   │           └── functions/        # Leaflet, preview, and calculation utilities
│   ├── Server/
│   │   └── setup.sh                  # Production deployment script (Nginx, Gunicorn, Supervisor)
│   └── Notes/                        # Nginx configuration notes
│
└── AstroMap-API/
    ├── src/
    │   ├── main.py                   # FastAPI entry point
    │   ├── Modules/
    │   │   ├── SkyMap.py             # Star map generation algorithm
    │   │   ├── Satellites.py         # TLE data fetching from TinyGS
    │   │   └── Cloudflare.py         # R2 cloud storage handler
    │   ├── Router/                   # API route handlers
    │   ├── Models/                   # Peewee ORM models
    │   ├── Schemas/                  # Pydantic validation schemas
    │   ├── Celery/                   # Task queue configuration
    │   ├── Data/                     # Templates, fonts, astronomical data files
    │   └── migrations/
    ├── tests/                        # Pytest test suite
    ├── docker-compose.yml            # Full stack: app, nginx, mysql, redis, celery
    ├── Dockerfile
    └── Setup.sh                      # Bare-metal deployment script
```

---

## Quick Start

```bash
# 1. Processing Server (start first)
cd AstroMap-API
cp .env.example .env          # Configure credentials
docker compose up -d

# 2. Back-End
cd AstroMap/Back-End/SRC
uv sync
cp .env.example .env          # Configure credentials
uv run python manage.py migrate --settings=sagittarius.settings.dev
uv run python manage.py runserver --settings=sagittarius.settings.dev

# 3. Front-End
cd AstroMap/Front-End/SRC/astromap
yarn install
yarn dev
```

See the [Installation Guide](docs/installation.md) for detailed setup instructions, environment variables, and troubleshooting.

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System design, component communication, data flows, security model |
| [Installation Guide](docs/installation.md) | Step-by-step setup for development (all 3 components) |
| [Back-End API Reference](docs/api-backend.md) | All Django REST endpoints with request/response examples |
| [Processing API Reference](docs/api-processing.md) | AstroMap-API endpoints, Celery tasks, Docker services |
| [Database Schema](docs/database.md) | ER diagrams, table definitions, migrations |
| [Front-End Guide](docs/frontend.md) | Vue components, routing, state management, features |
| [Deployment Guide](docs/deployment.md) | Production setup, Nginx, Gunicorn, SSL, checklists |

---

## Contributing

Contributions are welcome! Here's how to get started:

1. **Fork** the repository
2. **Create a branch** for your feature or fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** and test them
4. **Run tests**:
   ```bash
   # Back-End
   cd AstroMap/Back-End/SRC
   uv run python manage.py test --settings=sagittarius.settings.dev

   # AstroMap-API
   cd AstroMap-API
   uv run pytest
   ```
5. **Submit a Pull Request** with a clear description of your changes

### Development Guidelines

- Follow existing code style and project conventions
- Write tests for new functionality
- Keep commits focused and descriptive
- Update documentation when adding or changing features

---

## License

This project is licensed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**.

This means:
- You can use, study, modify, and distribute this software freely.
- Any modifications you distribute must also be released under AGPL-3.0.
- If you run a modified version as a network service (e.g., a hosted web app), you must also make your modified source code available to users.

See the [LICENSE](LICENSE) file for the full license text.

---

## Acknowledgments

- [NASA Open APIs](https://api.nasa.gov/) for the Astronomy Picture of the Day
- [Skyfield](https://rhodesmill.org/skyfield/) for astronomical calculations
- [TinyGS](https://tinygs.com/) for satellite TLE data
- [Freepik](https://www.freepik.com/) for icons used in the application
- [FastAPI](https://fastapi.tiangolo.com/) and [Django](https://www.djangoproject.com/) communities

### Front-End Design

The UI was not built from scratch — I started from a public template by [TemplateDeck](https://templatedeck.com) and adapted it progressively to fit the application's needs. The original design served as the visual foundation; all feature-specific components, integrations, and application logic were built on top of it.

> Design influenced by [TemplateDeck](https://templatedeck.com)
