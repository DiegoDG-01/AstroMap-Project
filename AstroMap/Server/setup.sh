#!/bin/bash

# Project configuration
NAME_PROJECT=AstroMap

APP_INTERNAL_NAME=sagittarius

# Linux configuration
LINUX_USER=astro
LINUX_PASSWORD=TEST001

# PostgreSQL configuration
POSTGRES_USER=astro
POSTGRES_PASSWORD=TEST0011
POSTGRES_DB_NAME=astromap

# Paths of the project
USER_HOME_PATH=/home/$LINUX_USER
PROJECT_PATH=$USER_HOME_PATH/AstroMap
VENV_PATH=$PROJECT_PATH/.venv
LOGS_PATH=$USER_HOME_PATH/Logs

# Ngix configuration
SERVER_IP=astromap.app


echo ""
echo "======= INITIALIZING SERVER CONFIGURATION ======="
echo

echo "======= #1: Updating system linux ======="
sudo apt-get -qq update -y > /dev/null && sudo apt-get -qq upgrade -y > /dev/null

echo "======= #2: Installing dependencies to use PostgreSQL in Django ======="
sudo apt-get -qq install build-essential libpq-dev python3-dev -y > /dev/null

echo "======= #3: Installing PostgreSQL ======="
sudo apt-get -qq install postgresql postgresql-contrib -y > /dev/null

echo "======= #4: Installing NGINX ======="
sudo apt-get -qq install nginx -y > /dev/null

echo "======= #5: Installing Supervisor ======="
sudo apt-get -qq install supervisor -y > /dev/null

echo "======= #6: Installing Virtual Environment ======="
sudo apt-get -qq install virtualenv -y > /dev/null

echo "======= #8: Initializing Services ======="
echo "======= #8.1: Starting PostgreSQL ======="
sudo service postgresql start
echo "======= #8.2: Starting NGINX ======="
sudo service nginx start
echo "======= #8.3: Starting Supervisor ======="
sudo service supervisor start

echo "======= #9: Creating user for the project ======="
sudo adduser --system --quiet --shell=/bin/bash --home=$USER_HOME_PATH --group $LINUX_USER
sudo usermod -aG sudo $LINUX_USER
echo "$LINUX_USER:$LINUX_PASSWORD" | sudo chpasswd

echo "======= #10: Creating PostgreSQL user for the project ======="
sudo su - postgres -c "createuser -s $POSTGRES_USER"
sudo su - postgres -c "createdb $POSTGRES_DB_NAME --owner=$POSTGRES_USER"
sudo -u postgres psql -c "ALTER USER $POSTGRES_USER WITH PASSWORD '$POSTGRES_PASSWORD';"

echo "======= #11: Creating project folders ======="
sudo mkdir -p $PROJECT_PATH/Front-End
sudo mkdir -p $PROJECT_PATH/Back-End
sudo mkdir -p $VENV_PATH
sudo mkdir -p $LOGS_PATH

echo "======= #12: Assigning ownership of the project to the user ======="
sudo chown -R $LINUX_USER:$LINUX_USER $USER_HOME_PATH/
sudo chmod +rx $USER_HOME_PATH

echo "======= #13: Creating Gunicorn configuration file ======="
if ! [ -e "$VENV_PATH/gunicorn_start" ]; then
  sudo tee $VENV_PATH/gunicorn_start <<EOF
#!/bin/bash
NAME=$NAME_PROJECT
DIR=$PROJECT_PATH/Back-End/
USER=$LINUX_USER
GROUP=$LINUX_USER
WORKERS=3
BIND=unix:$VENV_PATH/gunicorn.sock
DJANGO_SETTINGS_MODULE=$APP_INTERNAL_NAME.settings.production
DJANGO_WSGI_MODULE=$APP_INTERNAL_NAME.wsgi
LOG_LEVEL=error

source $VENV_PATH/bin/activate

export DJANGO_SETTINGS_MODULE=\$DJANGO_SETTINGS_MODULE
export PYTHONPATH=\$DIR:\$PYTHONPATH

exec $VENV_PATH/bin/gunicorn \${DJANGO_WSGI_MODULE}:application \
  --name \$NAME \
  --workers \$WORKERS \
  --user=\$USER --group=\$GROUP \
  --bind=\$BIND \
  --log-level=\$LOG_LEVEL \
  --log-file=-
EOF
  fi

echo "======= #14: Convert Gunicorn configuration file to executable ======="
sudo chmod a+x $VENV_PATH/gunicorn_start

echo "======= #15: Creating Supervisor configuration file ======="
if ! [ -e "/etc/supervisor/conf.d/$NAME_PROJECT.conf" ]; then
  sudo tee /etc/supervisor/conf.d/$NAME_PROJECT.conf <<EOF
[program:$NAME_PROJECT]
command = $VENV_PATH/gunicorn_start
user = $LINUX_USER
auto_start = true
autorestart = true
redirect_stderr = true
stdout_logfile = $LOGS_PATH/gunicorn-error.log
EOF
  fi

echo "======= #15: Reload Supervisor configuration ======="
sudo supervisorctl reread
sudo supervisorctl update

echo "======= #16: Creating NGINX configuration file ======="
if ! [ -e "/etc/nginx/sites-available/$NAME_PROJECT" ]; then

  sudo tee /etc/nginx/sites-available/$NAME_PROJECT <<EOF
upstream django_app {
  server unix:$VENV_PATH/gunicorn.sock fail_timeout=0;
}

server {
  listen 443 ssl;
  listen [::]:443;

  server_name $SERVER_IP;

  keepalive_timeout 5;
  client_max_body_size 4G;

  ssl_certificate /etc/nginx/ssl/astromap.app_ssl_certificate.cer;
  ssl_certificate_key /etc/nginx/ssl/*.astromap.app_private_key.key;
  ssl_trusted_certificate /etc/nginx/ssl/*.astromap.app_ssl_certificate_INTERMEDIATE.cer;

  access_log $LOGS_PATH/nginx-access.log;
  error_log $LOGS_PATH/nginx-error.log;

  location / {
    alias /home/astro/AstroMap/Front-End/;
    try_files uri $uri/ /index.html;
  }

  location /api/v1.0/ {
    proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    proxy_set_header Host \$http_host;
    proxy_redirect off;
    proxy_pass http://django_app;
  }
}

server {
  listen 80;
  server_name $SERVER_IP;
  return 301 https://\$server_name\$request_uri;
}
EOF
  fi

echo "======= #17: Creating symbolic link for NGINX configuration file ======="
sudo ln -s /etc/nginx/sites-available/$NAME_PROJECT /etc/nginx/sites-enabled/$NAME_PROJECT

echo "======= #18: Removing default NGINX configuration file ======="
sudo rm /etc/nginx/sites-enabled/default

echo "======= #19: Reload NGINX configuration ======="
sudo nginx -t # 2024/02/07 21:08:46 [emerg] 8285#8285: invalid number of arguments in "alias" directive in /etc/nginx/sites-enabled/AstroMap:22
sudo service nginx restart

echo "======= INSTALLATION FINISHED ======="