import logging
from .base import *
from os import getenv

# Configuring logging for Django
logging.basicConfig(filename=str(Path(f'{BASE_DIR}/Data/Logs/Django.log')), level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = False

ALLOWED_HOSTS = ['10.10.10.10']

# Database
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': getenv("DB-Name"),
        'USER': getenv("DB-User"),
        'PASSWORD': getenv("DB-Password"),
        'HOST': getenv("DB-Host"),
        'PORT': getenv("DB-Port"),
    }
}

# Configuring additional for REST FRAMEWORK
REST_FRAMEWORK.update({
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    )}
)
