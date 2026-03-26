# AstroMap-API Reference (Processing Server)

The AstroMap-API is a FastAPI service that handles computationally intensive tasks: star map generation, satellite data management, and cloud storage.

Base URL: `/`

> **Note:** This API is protected by Nginx IP whitelisting. In production, only the Back-End server can reach it.

---

## Health Check

### GET `/health`

Check if the API is running.

**Response (200):**
```json
{
  "status": "OK"
}
```

### GET `/`

Redirects to `/health` (HTTP 303).

---

## Sky Map

### POST `/skymap/create`

Start the asynchronous generation of a star map. Returns immediately; the map is processed by a Celery worker in the background.

**Request:**
```json
{
  "MapUID": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "UserID": "user-uuid-string",
  "Location": "Mexico City, Mexico",
  "Date_Time": "2025-03-15 21:30",
  "Design": {
    "Base": {"Color": "Black", "Selected": 0},
    "Circle": {"Color": "White", "Selected": 0},
    "Stars": {"Color": "White"},
    "Text": {"Color": "White"}
  }
}
```

**Schema fields:**

| Field | Type | Description |
|-------|------|-------------|
| `MapUID` | string | Unique identifier for this map (UUID from Back-End) |
| `UserID` | string | User UUID from Back-End |
| `Location` | string | Human-readable location name |
| `Date_Time` | datetime | Date and time for the star chart (`YYYY-MM-DD HH:MM`) |
| `Design` | object | Visual customization options |

**Response (201):**
```json
{
  "status": "success",
  "message": "El mapa se esta generando"
}
```

**Response (409):**
```json
{
  "detail": "Error, el mapa ya existe"
}
```

**Response (500):**
```json
{
  "detail": "Error al crear el mapa"
}
```

### What happens after creation

The Celery worker processes the map through these steps:

1. **Geocode** — Converts the location name to lat/lon coordinates using geopy (Nominatim). Caches results in the `frequency_search` table.
2. **Timezone** — Determines the timezone from coordinates using `timezonefinder`. Converts the input time to UTC.
3. **Astronomical calculation** — Loads `de421.bsp` ephemeris and the Hipparcos star catalog. Computes star positions using stereographic projection via Skyfield.
4. **Chart rendering** — Creates a 10x10 Matplotlib figure with stars plotted (limiting magnitude: 10, max star size: 100). Saves at 300 DPI with transparent background.
5. **Image composition** — Overlays the star chart on a background template. Adds circle decoration, location text, and date/time text using OpenSans-Italic font (size 30).
6. **Upload** — Uploads the final PNG to Cloudflare R2 at path `{user_id}/Maps/{filename}`.
7. **Update** — Sets the map status to `created` and stores the public URL.

---

### GET `/skymap/check_status/{map_uid}`

Check the generation progress of a star map.

**Parameters:**
| Name | In | Type | Description |
|------|-----|------|-------------|
| `map_uid` | path | string | The map UUID |

**Response (200) — In progress:**
```json
{
  "status": "in_progress"
}
```

**Response (200) — Completed:**
```json
{
  "status": "completed",
  "url": "https://astromap.work/user-uuid/Maps/sky_map_abcdefghij.png"
}
```

**Response (200) — Error:**
```json
{
  "status": "error"
}
```

**Response (404):**
```json
{
  "detail": "Mapa no encontrado"
}
```

---

### DELETE `/skymap/delete/{map_uid}`

Delete a star map from cloud storage and the database.

**Parameters:**
| Name | In | Type | Description |
|------|-----|------|-------------|
| `map_uid` | path | string | The map UUID |

**Response (200):**
```json
{
  "status": "success",
  "message": "El mapa se ha eliminado correctamente"
}
```

**Response (404):**
```json
{
  "detail": "Mapa no encontrado"
}
```

---

## Satellites

### GET `/satellites/tle`

Get TLE (Two-Line Element) data for all tracked satellites. If the database is empty, data is fetched from TinyGS automatically.

**Response (200):**
```json
[
  {"id": 1, "name": "NORBI"},
  {"id": 2, "name": "FEES"},
  {"id": 3, "name": "BINAR-1"}
]
```

**Response (204):** No content (no satellites available after update attempt)

**Response (500):**
```json
{
  "detail": "Error to comunicate with the API server"
}
```

---

### GET `/satellites/tle/{name}`

Get TLE data for a specific satellite by name.

**Parameters:**
| Name | In | Type | Description |
|------|-----|------|-------------|
| `name` | path | string | Satellite name |

**Response (200):**
```json
{
  "name": "NORBI",
  "info": "Description from TinyGS API",
  "tle_line_1": "1 99999U 21001A   25074.50000000  .00000000  00000-0  00000-0 0  9999",
  "tle_line_2": "2 99999  97.5000 100.0000 0010000   0.0000   0.0000 15.00000000    01"
}
```

**Response (404):**
```json
{
  "detail": "Satellite not found"
}
```

---

## Database Models

### Map

| Column | Type | Description |
|--------|------|-------------|
| `id` | AutoField (PK) | Auto-increment ID |
| `user_uuid` | CharField | User UUID from Back-End |
| `map_uuid` | CharField (unique) | Map UUID |
| `url` | CharField | Public URL to the generated PNG |
| `status` | CharField | `in_progress`, `created`, or `error` |
| `downloaded` | BooleanField | Whether the map has been downloaded (default: false) |

### Satellite

| Column | Type | Description |
|--------|------|-------------|
| `id` | AutoField (PK) | Auto-increment ID |
| `name` | CharField | Satellite name |
| `tle_line_1` | CharField | TLE line 1 |
| `tle_line_2` | CharField | TLE line 2 |
| `info` | TextField | Description from TinyGS |
| `datetime` | DateTimeField | Last update timestamp |

### FrequencySearch

| Column | Type | Description |
|--------|------|-------------|
| `search` | CharField | Location search string |
| `latitude` | CharField | Resolved latitude |
| `longitude` | CharField | Resolved longitude |
| `frequency` | IntegerField | Number of times this location has been searched |

---

## Celery Tasks

### Scheduled (Celery Beat)

| Task | Schedule | Description |
|------|----------|-------------|
| `delete_downloaded_skymaps` | Weekly (Sunday) | Deletes maps with `downloaded=True` and `status=created` from R2 and database |
| `update_satellites_info` | Every minute | Fetches latest TLE data from TinyGS, updates satellite descriptions |

### On-demand

| Task | Triggered by | Description |
|------|-------------|-------------|
| `SkyMap.create` | `POST /skymap/create` | Full star map generation pipeline |

---

## Docker Services

| Service | Image | Port | Role |
|---------|-------|------|------|
| `app` | diegodg01/astromap-api:latest | 8000 | FastAPI application |
| `nginx` | nginx:1.27.5-alpine | 80 | Reverse proxy with IP whitelist |
| `mysql` | mysql:8.3 | 3306 (internal) | Database |
| `redis` | redis:7.4.3-alpine | 6379 (internal) | Celery broker and result backend |
| `celery_worker` | diegodg01/astromap-api:latest | — | Background task processor |

---

## Environment Variables

| Variable | Example | Description |
|----------|---------|-------------|
| `db_name` | AstroMap | MySQL database name |
| `db_user` | Astro | MySQL username |
| `db_password` | — | MySQL password |
| `db_host` | mysql | MySQL host (Docker service name) |
| `db_port` | 3306 | MySQL port |
| `endpoint_cloudflare` | https://xxx.r2.cloudflarestorage.com | Cloudflare R2 endpoint |
| `aws_access_key` | — | R2 access key |
| `aws_secret_key` | — | R2 secret key |
| `bucket_name` | astromap | R2 bucket name |
| `bucket_region` | us-east-1 | R2 region |
| `url_bucket` | https://astromap.work | Public URL prefix for stored files |
| `url_api_tinygs` | https://api.tinygs.com/v1/satellite/ | TinyGS satellite info API |
| `url_tle_tinygs` | https://api.tinygs.com/v1/tinygs_supported.txt | TinyGS TLE data file |
