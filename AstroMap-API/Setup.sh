#!/bin/bash

# Name of the project
NAME_PROJECT="AstroMap-API"

# Linux user for the project
LINUX_USER=astromap
LINUX_PASSWORD=EXAMPLE

# MariaDB user for the project
MARIADB_USER=astromap
MARIADB_NAME_DB=astromap
MARIADB_PASSWORD=EXAMPLE

# Path for the project
USER_HOME_PATH=/home/$LINUX_USER
PROJECT_PATH=$USER_HOME_PATH/AstroMap-API
VENV_PATH=$USER_HOME_PATH/.venv
LOGS_PATH=$USER_HOME_PATH/Logs

# Server IP
SERVER_IP=10.10.10.10


echo "======= Installing API ======="

echo "======= #1: Updating system linux ======="
sudo apt-get -qq update -y > /dev/null && sudo apt-get -qq upgrade -y > /dev/null

echo "======= #2: Install dependencies ======="
sudo apt-get -qq install build-essential libpq-dev python3-dev > /dev/null

echo "======= #3: Install redis ======="
sudo apt-get -qq install redis -y > /dev/null

echo "======= #4: Install mariadb ======="
sudo apt-get -qq install mariadb-server -y > /dev/null

echo "======= #5: Install nginx ======="
sudo apt-get -qq install nginx -y > /dev/null

echo "======= #6: Installing Virtual Environment ======="
sudo apt-get -qq install virtualenv -y > /dev/null

echo "======= #7: Installing Supervisor ======="
sudo apt-get -qq install supervisor -y > /dev/null

echo "======= #8: Initializing services ======="
echo "======= #8.1: Redis ======="
sudo service redis start

echo "======= #8.2: MariaDB ======="
sudo service mysql start

echo "======= #8.3: Nginx ======="
sudo service nginx start

echo "======= #8.4: Supervisor ======="
sudo service supervisor start

echo "======= #9: Configuring MariaDB ======="
sudo mysql_secure_installation

echo "======= #10: Creating database for MariaDB ======="
sudo mysql -e "CREATE DATABASE $MARIADB_NAME_DB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
sudo mysql -e "CREATE USER '$MARIADB_USER'@'localhost' IDENTIFIED BY '$MARIADB_PASSWORD';"
sudo mysql -e "GRANT ALL PRIVILEGES ON $MARIADB_NAME_DB.* TO $MARIADB_USER@'localhost';"
sudo mysql -e "FLUSH PRIVILEGES;"

echo "======= #11: Creating user for the project ======="
sudo adduser --system --quiet --shell=/bin/bash --home=$USER_HOME_PATH --group $LINUX_USER
sudo usermod -aG sudo $LINUX_USER
echo "$LINUX_USER:$LINUX_PASSWORD" | sudo chpasswd

echo "======= #12: Creating project folders ======="
sudo mkdir -p $PROJECT_PATH
sudo mkdir -p $VENV_PATH
sudo mkdir -p $LOGS_PATH
sudo mkdir -p $LOGS_PATH/Celery
sudo mkdir -p $LOGS_PATH/Nginx
sudo mkdir -p $LOGS_PATH/Gunicorn

echo "======= #13: Assigning ownership of the project to the user ======="
sudo chown -R $LINUX_USER:$LINUX_USER $USER_HOME_PATH/
sudo chmod +rx $USER_HOME_PATH

echo "======= #14: Creating Gunicon configuration file ======="
sudo tee $VENV_PATH/gunicorn_start <<EOF
#!/bin/bash
NAME=$NAME_PROJECT
DIR=$PROJECT_PATH
USER=$LINUX_USER
GROUP=$LINUX_USER
WORKERS=3
WORKER_CLASS=uvicorn.workers.UvicornWorker
VENV=$VENV_PATH/bin/activate
BIND=unix:$VENV_PATH/gunicorn.sock
LOG_LEVEL=error

cd \$DIR
source \$VENV

exec gunicorn main:app \
  --name \$NAME \
  --workers \$WORKERS \
  --worker-class \$WORKER_CLASS \
  --user=\$USER \
  --group=\$GROUP \
  --bind=\$BIND \
  --log-level=\$LOG_LEVEL \
  --log-file=-
EOF

echo "======= #15: Creating Celery configuration file ======="
sudo tee $VENV_PATH/celery_start <<EOF
#!/bin/bash
LOG_LEVEL=INFO

DIR=$PROJECT_PATH
VENV=$VENV_PATH/bin/activate

cd \$DIR
source \$VENV

exec celery -A Celery.celery_app worker --loglevel=\$LOG_LEVEL
EOF

echo "======= #16: Creating Celery Beats configuration file ======="
sudo tee $VENV_PATH/celery_beats <<EOF
#!/bin/bash
LOG_LEVEL=INFO

DIR=$PROJECT_PATH
VENV=$VENV_PATH/bin/activate

cd \$DIR
source \$VENV

exec celery -A Celery.beat beat --loglevel=\$LOG_LEVEL
EOF

echo "======= #17: Convert Gunicorn files to executable ======="
sudo chmod u+x $VENV_PATH/gunicorn_start
sudo chmod u+x $VENV_PATH/celery_start
sudo chmod u+x $VENV_PATH/celery_beats

echo "======= #18: Configure Supervisor to run Gunicorn ======="
sudo tee /etc/supervisor/conf.d/$NAME_PROJECT.conf <<EOF
[program:$NAME_PROJECT]
command=$VENV_PATH/gunicorn_start
user=$LINUX_USER
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=$LOGS_PATH/Gunicorn/gunicorn-error.log
EOF

echo "======= #19: Configure Supervisor to run Celery ======="
sudo tee /etc/supervisor/conf.d/celery.conf <<EOF
[program:Celery$NAME_PROJECT]
command=$VENV_PATH/celery_start
user=$LINUX_USER
group=$LINUX_USER
autostart=true
autorestart=true
stderr_logfile=$LOGS_PATH/Celery/celery-worker-error.log
stdout_logfile=$LOGS_PATH/Celery/celery-worker-output.log
EOF

echo "======= #20: Configure Supervisor to run Celery Beats ======="
sudo tee /etc/supervisor/conf.d/celery_beats.conf <<EOF
[program:CeleryBeats$NAME_PROJECT]
command=$VENV_PATH/celery_beats
user=$LINUX_USER
group=$LINUX_USER
autostart=true
autorestart=true
stderr_logfile=$LOGS_PATH/Celery/celery-beats-error.log
stdout_logfile=$LOGS_PATH/Celery/celery-beats-output.log
EOF

echo "======= #21: Restarting Supervisor ======="
sudo supervisorctl reread
sudo supervisorctl update

echo "======= #22: Configure Nginx to run Gunicorn ======="
touch /etc/nginx/sites-available/$NAME_PROJECT

sudo tee /etc/nginx/sites-available/$NAME_PROJECT <<EOF
upstream app_server {
    server unix:$VENV_PATH/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;

    server_name $SERVER_IP;

    keepalive_timeout 5;
    client_max_body_size 2G;

    access_log $LOGS_PATH/Nginx/nginx-access.log;
    error_log $LOGS_PATH/Nginx/nginx-error.log;

    location / {
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header Host \$http_host;
        proxy_redirect off;

        if (!-f \$request_filename) {
            proxy_pass http://app_server;
            break;
        }
    }
}
EOF

echo "======= #22: Creating symbolic link for NGINX configuration file ======="
sudo ln -s /etc/nginx/sites-available/$NAME_PROJECT /etc/nginx/sites-enabled/$NAME_PROJECT

echo "======= #23: Removing default NGINX configuration file ======="
sudo rm /etc/nginx/sites-enabled/default

echo "======= #24: Reload NGINX configuration ======="
sudo nginx -t
sudo service nginx restart

echo "======= #25: Assign permissions fastapi user to project folder ======="
sudo chown -R $LINUX_USER:$LINUX_USER $USER_HOME_PATH
sudo chown -R $LINUX_USER:$LINUX_USER $VENV_PATH

echo "======= #26: Remenbers ======="
echo "1.- Restart supervisor when Github Actions deploy the project"
echo "sudo supervisorctl restart all"

echo "======= INSTALLATION FINISHED ======="
