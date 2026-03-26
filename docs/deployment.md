# Deployment Guide

Production deployment for AstroMap across two servers.

---

## Architecture Overview

```mermaid
graph LR
    subgraph main["Main Server (VPS)"]
        N1["Nginx (443)"] --> G["Gunicorn<br/>(Unix Socket)"]
        N1 --> S["Vue SPA<br/>(Static Files)"]
        G --> D["Django"]
        D --> PG[("PostgreSQL")]
        SV["Supervisor"] -.->|manages| G
    end

    subgraph proc["Processing Server (Docker)"]
        N2["Nginx (80)<br/>IP Whitelist"] --> F["FastAPI"]
        F --> M[("MySQL 8.3")]
        F --> R[("Redis 7.4")]
        R --> C["Celery Worker"]
        C --> CF["Cloudflare R2"]
    end

    Internet["Internet"] -->|HTTPS| N1
    D -->|HTTP| N2
```

---

## Main Server (Back-End + Front-End)

### Requirements

- Ubuntu/Debian Linux
- Nginx
- PostgreSQL
- Python 3.13+
- Supervisor
- SSL/TLS certificate

### Automated Setup

A deployment script is provided at `AstroMap/Server/setup.sh`. It handles:

1. System update and dependency installation
2. PostgreSQL database and user creation
3. Nginx configuration (SSL, static files, reverse proxy)
4. Gunicorn with Supervisor process management
5. Directory structure and permissions

```bash
# Review and customize variables at the top of the script before running
sudo bash AstroMap/Server/setup.sh
```

### Manual Setup

#### 1. Install system dependencies

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-dev libpq-dev nginx postgresql supervisor
```

#### 2. PostgreSQL

```bash
sudo -u postgres psql
```

```sql
CREATE USER astro WITH PASSWORD 'your_secure_password';
CREATE DATABASE astromap OWNER astro;
\q
```

#### 3. Backend

```bash
cd AstroMap/Back-End/SRC

# Install dependencies
uv sync

# Configure .env (see Environment Variables in installation.md)

# Run migrations
uv run python manage.py migrate --settings=sagittarius.settings.production

# Collect static files
uv run python manage.py collectstatic --settings=sagittarius.settings.production
```

#### 4. Frontend build

```bash
cd AstroMap/Front-End/SRC/astromap

# Set production API URL in .env
# VUE_APP_ASTROMAP_URL="https://astromap.app/api/v1.0/"

# Also update axios.defaults.baseURL in src/main.ts

yarn install
yarn build
```

The built files will be in `dist/`. Configure Nginx to serve them.

#### 5. Gunicorn

Create a start script (e.g., `/home/astro/gunicorn_start.sh`):

```bash
#!/bin/bash
NAME="AstroMap"
DIR=/home/astro/AstroMap/Back-End/SRC
WORKERS=3
WORKER_CLASS=uvicorn.workers.UvicornWorker
BIND=unix:/var/www/gunicorn.sock
DJANGO_SETTINGS_MODULE=sagittarius.settings.production
LOG_LEVEL=info

cd $DIR
exec /home/astro/.venv/bin/gunicorn sagittarius.wsgi:application \
  --name $NAME \
  --workers $WORKERS \
  --worker-class $WORKER_CLASS \
  --bind $BIND \
  --log-level $LOG_LEVEL
```

```bash
chmod +x /home/astro/gunicorn_start.sh
```

#### 6. Supervisor

Create `/etc/supervisor/conf.d/astromap.conf`:

```ini
[program:astromap]
command=/home/astro/gunicorn_start.sh
user=astro
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/astro/Logs/gunicorn.log
```

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start astromap
```

#### 7. Nginx

Create `/etc/nginx/sites-available/astromap`:

```nginx
server {
    listen 80;
    server_name astromap.app;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name astromap.app;

    ssl_certificate /path/to/fullchain.pem;
    ssl_certificate_key /path/to/privkey.pem;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml;

    # Frontend — Vue SPA static files
    location / {
        root /home/astro/AstroMap/Front-End/SRC/astromap/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend — Django API
    location /api/ {
        proxy_pass http://unix:/var/www/gunicorn.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Django admin
    location /admin/ {
        proxy_pass http://unix:/var/www/gunicorn.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Access and error logs
    access_log /home/astro/Logs/nginx_access.log;
    error_log /home/astro/Logs/nginx_error.log;
}
```

```bash
sudo ln -s /etc/nginx/sites-available/astromap /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Processing Server (AstroMap-API)

### Requirements

- Docker and Docker Compose
- Cloudflare R2 bucket (or any S3-compatible storage)

### Deploy

```bash
cd AstroMap-API

# Configure .env (see api-processing.md for all variables)

# Start all services
docker compose up -d
```

### Verify

```bash
# Check service health
docker compose ps

# Check API
curl http://localhost/health

# Check logs
docker compose logs -f app
docker compose logs -f celery
```

### Nginx IP Whitelist

The `nginx/conf.d/default.conf` restricts access by IP:

```nginx
allow 50.21.182.224;    # Main server IP
allow 129.213.115.206;  # Secondary IP
deny all;
```

Update these IPs to match your Main Server's public IP address.

### Update deployment

```bash
# Pull latest image
docker compose pull

# Restart with new image
docker compose up -d

# Check logs for issues
docker compose logs -f app
```

---

## SSL/TLS Certificates

For the Main Server, use [Let's Encrypt](https://letsencrypt.org/) with Certbot:

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d astromap.app
```

Certbot auto-renews certificates. Verify with:

```bash
sudo certbot renew --dry-run
```

---

## Log Locations

### Main Server

| Log | Path |
|-----|------|
| Django | `/home/astro/AstroMap/Back-End/SRC/Data/Logs/Django.log` |
| Gunicorn | `/home/astro/Logs/gunicorn.log` |
| Nginx access | `/home/astro/Logs/nginx_access.log` |
| Nginx error | `/home/astro/Logs/nginx_error.log` |

### Processing Server

| Log | Access |
|-----|--------|
| FastAPI | `docker compose logs app` |
| Celery | `docker compose logs celery` |
| Nginx | `docker compose logs nginx` |
| MySQL | `docker compose logs mysql` |

---

## Checklist

### Before deploying

- [ ] Update `ALLOWED_HOSTS` in `production.py` with your domain
- [ ] Set a secure `SECRET_KEY` in `.env`
- [ ] Configure PostgreSQL credentials in `.env`
- [ ] Set the correct `IP-Server` (AstroMap-API address)
- [ ] Configure SMTP credentials for email
- [ ] Set the NASA API key
- [ ] Update Nginx IP whitelist in AstroMap-API
- [ ] Configure Cloudflare R2 credentials
- [ ] Build the frontend with production API URL
- [ ] Set up SSL/TLS certificates

### After deploying

- [ ] Verify `https://yourdomain.com` loads the Vue SPA
- [ ] Verify `https://yourdomain.com/api/v1.0/nasa/apod/` returns data
- [ ] Test user registration and email activation
- [ ] Test star map creation end-to-end
- [ ] Check all logs for errors
- [ ] Verify Celery Beat scheduled tasks are running
