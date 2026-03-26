# Database Schema

AstroMap uses two separate databases, one for each backend service.

---

## Back-End Database (PostgreSQL)

Used in production. SQLite in development.

### Entity Relationship

```mermaid
erDiagram
    User ||--o{ Map : creates
    User {
        int id PK
        uuid uuid UK
        string username UK
        string email UK
        string first_name
        string last_name
        image image
        bool is_active
        bool is_staff
        bool is_superuser
        datetime date_joined
        string password
    }
    Map {
        int id PK
        int user_id FK
        uuid map_uid UK
        string name
        string url
        string location
        string visualization_date
        string status_code
        datetime date
    }
```

### User

Custom user model extending Django's `AbstractUser`.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | BigAutoField | PK | Auto-increment |
| `uuid` | UUIDField | Unique, non-editable | Public identifier (uuid4) |
| `username` | CharField(255) | Unique, required | Login name |
| `email` | EmailField(255) | Unique, required | Email address |
| `first_name` | CharField(255) | Nullable, blank | First name |
| `last_name` | CharField(255) | Nullable, blank | Last name |
| `image` | ImageField | Nullable, blank | Profile picture (upload to `media/profile/`) |
| `password` | CharField | Required | Hashed password (Django default) |
| `is_active` | BooleanField | Default: True | Account active |
| `is_staff` | BooleanField | Default: False | Admin access |
| `is_superuser` | BooleanField | Default: False | Superuser |
| `date_joined` | DateTimeField | Auto | Registration date |

**Authentication fields:**
- `USERNAME_FIELD`: `username`
- `REQUIRED_FIELDS`: `email`, `password`

### Map

Star map metadata. The actual image is stored in Cloudflare R2.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | BigAutoField | PK | Auto-increment |
| `user` | ForeignKey(User) | CASCADE | Owner |
| `map_uid` | UUIDField | Unique, non-editable | UUID shared with AstroMap-API |
| `name` | CharField(200) | Blank | Generated filename (e.g., `sky_map_abcdefghij.png`) |
| `url` | CharField(255) | Blank | Public URL to the image on R2 |
| `location` | CharField(200) | Required | Location label (e.g., "Mexico City, Mexico") |
| `visualization_date` | CharField(200) | Required | Date and time string (e.g., "2025-03-15 21:30") |
| `status_code` | CharField(200) | Default: `in_progress` | `in_progress` / `completed` / `error` |
| `date` | DateTimeField | auto_now_add | Creation timestamp |

---

## AstroMap-API Database (MySQL 8.3)

Runs inside Docker. Managed with Peewee ORM.

### Entity Relationship

```mermaid
erDiagram
    Map {
        int id PK
        string user_uuid
        string map_uuid UK
        string url
        string status
        bool downloaded
    }
    Satellite {
        int id PK
        string name
        string tle_line_1
        string tle_line_2
        text info
        datetime datetime
    }
    FrequencySearch {
        int id PK
        string search
        string latitude
        string longitude
        int frequency
    }
```

### maps

Tracks map generation jobs.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | AutoField | PK | Auto-increment |
| `user_uuid` | CharField | — | User UUID (from Back-End) |
| `map_uuid` | CharField | Unique | Map UUID (shared with Back-End) |
| `url` | CharField | — | R2 public URL (populated after generation) |
| `status` | CharField | Default: `in_progress` | `in_progress` / `created` / `error` |
| `downloaded` | BooleanField | Default: False | Flagged after first download; used for cleanup |

### satellites

Cached TLE data from TinyGS.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | AutoField | PK | Auto-increment |
| `name` | CharField | — | Satellite name |
| `tle_line_1` | CharField | — | TLE line 1 |
| `tle_line_2` | CharField | — | TLE line 2 |
| `info` | TextField | — | Description from TinyGS API |
| `datetime` | DateTimeField | Default: now | Last update timestamp |

### frequency_search

Caches geocoding results to avoid redundant API calls.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | AutoField | PK | Auto-increment |
| `search` | CharField | — | Location search string |
| `latitude` | CharField | — | Resolved latitude |
| `longitude` | CharField | — | Resolved longitude |
| `frequency` | IntegerField | Default: 1 | Search count (incremented on each cache hit) |

---

## How the Databases Relate

The Back-End and AstroMap-API databases are **independent** but share the `map_uid` (UUID) as a correlation key:

```mermaid
graph LR
    subgraph BE["Back-End (PostgreSQL)"]
        BE_Map["Map<br/>map_uid = abc-123"]
    end

    subgraph API["AstroMap-API (MySQL)"]
        API_Map["maps<br/>map_uuid = abc-123"]
    end

    BE_Map <-->|"Correlated by UUID"| API_Map
```

- The Back-End generates the UUID and sends it to AstroMap-API during `POST /skymap/create`
- Both systems store their own record with this UUID
- Status synchronization happens when the Back-End calls `GET /skymap/check_status/{map_uid}`

---

## Migrations

### Back-End

Uses Django's built-in migration system:

```bash
# Generate migrations
uv run python manage.py makemigrations --settings=sagittarius.settings.dev

# Apply migrations
uv run python manage.py migrate --settings=sagittarius.settings.dev
```

### AstroMap-API

Uses `peewee-migrate`. Tables are created automatically on application startup via the FastAPI lifespan handler:

```python
# src/main.py
@asynccontextmanager
async def lifespan(app: FastAPI):
    db.connect()
    db.create_tables([Map, Satellite, FrequencySearch])
    yield
    db.close()
```

Explicit migrations are in `src/migrations/All/`:
- `001_maps_add_downloaded.py` — Adds `downloaded` field to maps
- `002_change_uuid_field_to_charfield.py` — Changes UUID field type to CharField
