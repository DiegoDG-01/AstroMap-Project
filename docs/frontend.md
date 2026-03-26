# Front-End Documentation

Vue 3 Single Page Application with TypeScript.

---

## Tech Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| Vue 3 | 3.2.13 | UI framework (Composition API) |
| TypeScript | 4.5 | Type safety |
| Vite | 5.1.4 | Build tool and dev server |
| Pinia | 2.1.7 | State management |
| Vue Router | 4.0.3 | Client-side routing |
| Axios | 1.6.5 | HTTP client |
| Bootstrap 5 | 5.3.2 | CSS framework |
| Leaflet | 1.9.4 | Interactive 2D maps |
| CesiumJS | 1.85.0 | 3D globe visualization |
| satellite.js | 5.0.0 | Satellite position calculations |
| Fabric.js | 5.3.0 | Canvas manipulation for star map preview |

---

## Project Structure

```
src/
├── main.ts                    # App initialization, Axios config, plugins
├── App.vue                    # Root component, JWT auto-refresh
├── router/
│   ├── index.ts               # Router setup + auth guard
│   ├── homeRoutes.ts          # /, /about, /faq
│   ├── authRoutes.ts          # /auth/*
│   ├── skymapRoutes.ts        # /skymap, /skymap/album/
│   ├── satelliteRoutes.ts     # /satellite/list/, /satellite/list/:name
│   └── nasaRoutes.ts          # /apod
├── store/
│   └── auth.ts                # Pinia auth store (tokens, login state)
├── views/
│   ├── HomeView.vue           # Landing page
│   ├── AuthView.vue           # Auth pages (conditional rendering by route)
│   ├── SkymapView.vue         # Star map creator
│   ├── AlbumView.vue          # Star map gallery
│   ├── SatellitesView.vue     # Satellite list
│   ├── SatelliteView.vue      # Single satellite + 3D globe
│   ├── ApodView.vue           # NASA Picture of the Day
│   ├── AboutView.vue          # About page
│   ├── FaqView.vue            # FAQ page
│   └── PendingView.vue        # Email verification pending
├── components/
│   ├── Global/                # Shared components (NavBar, Footer, Input, Button, Toast)
│   ├── Forms/                 # LoginForm, RegisterForm, SkymapForm, Password/*
│   ├── Section/               # SkymapDesign, SatelliteMap, InfoPage, ActivationPage
│   └── Information/           # CardInfo, BoxInfo, AlbumCard, SplitterInfo
├── functions/
│   ├── LeafletMap.ts          # Map click handler + reverse geocoding
│   ├── PreviewMap.ts          # Fabric.js canvas for design preview
│   └── Calculate.ts           # satellite.js position calculations
└── assets/
    ├── styles/
    │   ├── global.css
    │   └── positions.css
    └── home/                  # Landing page images
```

---

## Routes

### Public routes

| Path | View | Description |
|------|------|-------------|
| `/` | HomeView | Landing page |
| `/about` | AboutView | About page |
| `/faq` | FaqView | FAQ page |
| `/apod` | ApodView | NASA Astronomy Picture of the Day |
| `/satellite/list/` | SatellitesView | All satellites list |
| `/satellite/list/:name` | SatelliteView | Satellite detail + 3D tracking |

### Auth routes

| Path | View | Description |
|------|------|-------------|
| `/auth/login` | AuthView → LoginForm | Login page |
| `/auth/register` | AuthView → RegisterForm | Registration page |
| `/auth/pending/activation` | AuthView → InfoPage | Email verification pending |
| `/auth/activate/:uid/:token` | AuthView → ActivationPage | Email activation handler |
| `/auth/password/reset` | AuthView → RecoverForm | Password reset request |
| `/auth/password/reset/pending` | AuthView → InfoPage | Password reset email sent |
| `/auth/password/reset/confirm/:uid/:token` | AuthView → ResetForm | New password form |

### Protected routes (require JWT)

| Path | View | Description |
|------|------|-------------|
| `/skymap` | SkymapView | Star map creator |
| `/skymap/album/` | AlbumView | User's star map gallery |

The auth guard in `router/index.ts` redirects to `/auth/login` if no `access_token` exists in `localStorage`.

---

## State Management (Pinia)

### Auth Store (`store/auth.ts`)

**State:**
| Field | Type | Description |
|-------|------|-------------|
| `access` | string | JWT access token |
| `refresh` | string | JWT refresh token |

**Getters:**
| Getter | Returns | Description |
|--------|---------|-------------|
| `isAuthenticated` | boolean | Checks `localStorage` for `access_token` |
| `getAccess` | string | Current access token |
| `getRefresh` | string | Current refresh token |

**Actions:**
| Action | Description |
|--------|-------------|
| `initializeStore()` | Loads tokens from `localStorage` into state |
| `setAccess(token)` | Updates access token in state |
| `setRefresh(token)` | Updates refresh token in state |
| `logout()` | Clears tokens from state and `localStorage` |

### Token lifecycle

1. **Login**: Stores `access_token` and `refresh_token` in `localStorage`
2. **App mount** (`App.vue`): Calls `initializeStore()`, sets `Authorization` header
3. **Auto-refresh**: `setInterval` in `App.vue` refreshes the access token every **1 hour**
4. **Refresh failure**: Clears all tokens, user must re-login
5. **Logout**: Calls `authStore.logout()`, removes tokens

---

## API Communication

### Axios Configuration

Set in `src/main.ts`:

```typescript
axios.defaults.baseURL = 'https://astromap.app/api/v1.0/'
```

> For local development, change this to `http://127.0.0.1:8000/api/v1.0/`

The JWT token is set as a global header in `App.vue`:

```typescript
axios.defaults.headers.common["Authorization"] = `JWT ${accessToken}`
```

### API calls by view

| View | Method | Endpoint | Description |
|------|--------|----------|-------------|
| LoginForm | POST | `auth/jwt/create/` | Login |
| RegisterForm | POST | `auth/users/` | Register |
| ActivationPage | POST | `auth/users/activation/` | Activate account |
| RecoverForm | POST | `auth/users/reset_password/` | Request password reset |
| ResetForm | POST | `auth/users/reset_password_confirm/` | Confirm reset |
| App.vue | POST | `auth/jwt/refresh/` | Refresh token (hourly) |
| AlbumView | GET | `skymaps/` | List user's maps |
| AlbumView | DELETE | `skymaps/{map_uid}/` | Delete a map |
| SkymapForm | POST | `skymaps/` | Create new map |
| SatellitesView | GET | `satellites/` | List all satellites |
| SatelliteView | GET | `satellites/{name}/` | Get satellite TLE |
| ApodView | GET | `nasa/apod/` | Get APOD |

---

## Key Features

### Star Map Creator (`SkymapView`)

The star map creation page consists of:

1. **SkymapForm** — Location selection (Leaflet map) + date/time pickers
2. **SkymapDesign** — Color theme and template selection controls
3. **PreviewMap** — Real-time Fabric.js canvas preview

**Location selection flow:**
- User clicks on the Leaflet map
- `LeafletMap.ts` reverse-geocodes coordinates via OpenStreetMap Nominatim
- Formats as "City, State, Country"
- Throttled to 1 request per 2 seconds

**Design customization:**
- Background template (multiple options per color: Black/White)
- Circle overlay (multiple options per color: White/Black)
- Star color (White/Black)
- Text color (White/Black)
- Live preview updates on the canvas

**Submission payload:**
```json
{
  "Location": "Mexico City, Mexico",
  "Date": "2025-03-15",
  "Time": "21:30",
  "Base": {"Color": "Black", "Selected": 0},
  "Circle": {"Color": "White", "Selected": 0},
  "Stars": {"Color": "White"},
  "Text": {"Color": "White"}
}
```

### Satellite Tracking (`SatelliteView`)

1. Fetches TLE data from the API
2. Stores TLE in `localStorage` as `TLE-{satelliteName}`
3. `Calculate.ts` uses `satellite.js` to compute real-time position from TLE
4. `SatelliteMap.vue` renders a CesiumJS 3D globe with the satellite position
5. Position updates every 1.5 seconds

### Star Map Album (`AlbumView`)

- Fetches all user maps from `GET /skymaps/`
- Displays cards for each map with status indicators
- **Completed maps**: Show image, download button, delete button
- **In-progress maps**: Show loading state
- **Error maps**: Show error message
- Download uses the `url` field to fetch the image directly from Cloudflare R2

---

## Build & Development

### Development

```bash
yarn dev
```

Starts Vite dev server with HMR at `http://localhost:8080`.

### Production build

```bash
yarn build
```

Outputs optimized files to `dist/`. Serve with Nginx or any static file server.

### Environment

The `.env` file contains:

```env
VUE_APP_ASTROMAP_URL="http://127.0.0.1:8000/api/v1.0/"
```

> **Important**: The Axios base URL in `main.ts` is currently hardcoded. For local development, update it manually.
