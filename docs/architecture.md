# Architecture

This document describes the overall architecture of AstroMap, the design decisions behind it, and how the components interact.

---

## Overview

AstroMap uses a **distributed architecture** with three independent components:

| Component | Technology | Responsibility |
|-----------|-----------|----------------|
| **Front-End** | Vue 3 + TypeScript | User interface (SPA) |
| **Back-End** | Django REST Framework | Authentication, CRUD operations, orchestration |
| **AstroMap-API** | FastAPI + Celery | Heavy computation (star map rendering, satellite data) |

---

## System Architecture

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
        NginxAPI["Nginx<br/>(IP Whitelist)"]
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
    Django -->|HTTP| NginxAPI
    NginxAPI --> FastAPI
    FastAPI --> MySQL
    FastAPI --> Redis
    FastAPI --> Celery
    Celery --> MySQL
    Celery --> R2
    Redis --> Celery
```

---

## Why Three Components?

### The Problem

Generating a star map requires:

1. **Geocoding** the location (geopy + Nominatim)
2. **Loading astronomical data** (~200MB ephemeris file + Hipparcos star catalog)
3. **Calculating star positions** using stereographic projection (Skyfield)
4. **Rendering a chart** with Matplotlib (10x10 figure, limiting magnitude 10)
5. **Composing the final image** — overlaying the chart on design templates with text (Pillow, 300 DPI)
6. **Uploading** the result to cloud storage (Cloudflare R2)

This process is **CPU-intensive** and can take several seconds. Running it on the same server as the API would block other requests.

### The Solution

| Component | Role | Justification |
|-----------|------|---------------|
| **Front-End** | Static SPA served by Nginx | Independent deployment, CDN-cacheable, no server-side rendering needed |
| **Back-End** | REST API on Django | Handles auth (JWT), user CRUD, and orchestrates calls to external services. Lightweight request/response cycle |
| **AstroMap-API** | Processing service on FastAPI + Celery | Isolates CPU-intensive work on a dedicated server. Celery processes maps asynchronously, so the API responds immediately |

---

## Communication Between Components

### Front-End ↔ Back-End

- **Protocol**: HTTPS (JWT in `Authorization` header)
- **Base URL**: `https://astromap.app/api/v1.0/`
- **Auth flow**: Djoser + SimpleJWT (access token 1h, refresh token 1d)

### Back-End ↔ AstroMap-API

- **Protocol**: HTTP (internal network, protected by Nginx IP whitelist)
- **Base URL**: `http://{IP-Server}/`
- **Security**: Nginx on AstroMap-API only allows requests from the Back-End server IP

### Back-End ↔ External Services

- **NASA API**: `https://api.nasa.gov/planetary/apod` (API key auth, 24h cache)
- **SMTP**: `smtp.ionos.mx:587` (TLS, for email verification and password reset)

---

## Star Map Generation Flow

This is the core feature. The flow spans all three components:

```mermaid
sequenceDiagram
    actor User
    participant FE as Front-End<br/>(Vue)
    participant BE as Back-End<br/>(Django)
    participant API as AstroMap-API<br/>(FastAPI)
    participant CL as Celery Worker
    participant R2 as Cloudflare R2

    User->>FE: Select location, date, design
    FE->>BE: POST /api/v1.0/skymaps/
    Note over BE: Validates JSON schema
    BE->>API: POST /skymap/create
    API->>API: Save record (status: in_progress)
    API->>CL: Queue generation task
    API-->>BE: 201 Created
    BE->>BE: Save Map to PostgreSQL
    BE-->>FE: 201 {message: "Map created"}

    rect rgb(40, 40, 60)
        Note over CL: Background Processing
        CL->>CL: Load ephemeris (de421.bsp)
        CL->>CL: Load Hipparcos star catalog
        CL->>CL: Geocode location (geopy)
        CL->>CL: Calculate timezone
        CL->>CL: Compute star positions (Skyfield)
        CL->>CL: Render chart (Matplotlib)
        CL->>CL: Compose final image (Pillow, 300 DPI)
        CL->>R2: Upload PNG
        CL->>API: Update status → completed + URL
    end

    loop Polling (user views album)
        FE->>BE: GET /api/v1.0/skymaps/
        BE->>API: GET /skymap/check_status/{map_uid}
        API-->>BE: {status, url}
        BE-->>FE: Map list with updated status
    end

    FE->>User: Display star map
```

---

## Satellite Data Flow

```mermaid
sequenceDiagram
    participant FE as Front-End<br/>(Vue)
    participant BE as Back-End<br/>(Django)
    participant API as AstroMap-API<br/>(FastAPI)
    participant TGS as TinyGS API

    FE->>BE: GET /api/v1.0/satellites/
    BE->>API: GET /satellites/tle

    alt Database empty
        API->>TGS: GET /v1/tinygs_supported.txt
        TGS-->>API: TLE data (3-line format)
        API->>API: Parse & store in MySQL
    end

    API-->>BE: [{id, name}, ...]
    BE-->>FE: Satellite list

    FE->>FE: satellite.js calculates<br/>real-time position from TLE
    FE->>FE: CesiumJS renders 3D globe
```

Satellite TLE data is updated automatically by Celery Beat (every minute).

---

## Authentication Flow

```mermaid
sequenceDiagram
    actor User
    participant FE as Front-End
    participant BE as Back-End
    participant SMTP as SMTP Server

    User->>FE: Register (username, email, password)
    FE->>BE: POST /api/v1.0/auth/users/
    BE->>SMTP: Send activation email
    BE-->>FE: 201 Created
    FE->>FE: Redirect to pending page

    User->>FE: Click activation link
    FE->>BE: POST /api/v1.0/auth/users/activation/
    BE-->>FE: Account activated

    User->>FE: Login (username, password)
    FE->>BE: POST /api/v1.0/auth/jwt/create/
    BE-->>FE: {access, refresh}
    FE->>FE: Store tokens in localStorage
    FE->>FE: Set Authorization header

    loop Every hour
        FE->>BE: POST /api/v1.0/auth/jwt/refresh/
        BE-->>FE: New access token
    end
```

---

## Data Storage

| Store | Technology | Location | Data |
|-------|-----------|----------|------|
| User database | PostgreSQL | Main Server | Users, star map metadata |
| Processing database | MySQL 8.3 | Processing Server (Docker) | Map jobs, satellite TLE, search cache |
| Task broker | Redis 7.4 | Processing Server (Docker) | Celery task queue and results |
| File storage | Cloudflare R2 | Cloud (S3-compatible) | Generated star map PNGs |
| Frontend state | localStorage | Browser | JWT tokens, satellite TLE cache |

---

## Network Security

### Main Server
- Nginx terminates SSL/TLS (port 443)
- HTTP → HTTPS redirect
- Gunicorn communicates via Unix socket (`/var/www/gunicorn.sock`)

### Processing Server
- Nginx IP whitelist — only the Main Server IP can reach AstroMap-API
- MySQL, Redis not exposed externally (Docker internal network)
- Two Docker networks:
  - `backend` (bridge): internal services
  - `public` (bridge): Nginx only

```mermaid
graph TD
    subgraph Docker["Docker Compose"]
        subgraph public["Network: public"]
            Nginx["Nginx<br/>:80"]
        end
        subgraph backend["Network: backend"]
            Nginx
            App["FastAPI<br/>:8000"]
            MySQL["MySQL<br/>:3306"]
            Redis["Redis<br/>:6379"]
            Celery["Celery Worker"]
        end
    end

    Internet["Main Server IP"] -->|Whitelisted| Nginx
    Nginx --> App
    App --> MySQL
    App --> Redis
    Redis --> Celery
    Celery --> MySQL
```

---

## Scheduled Tasks (Celery Beat)

| Task | Schedule | Description |
|------|----------|-------------|
| `update_satellites_info` | Every minute | Fetches latest TLE data from TinyGS and updates satellite descriptions |
| `delete_downloaded_skymaps` | Weekly (Sunday) | Deletes maps marked as `downloaded=True` from R2 and database |
