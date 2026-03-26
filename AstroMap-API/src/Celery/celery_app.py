from celery import Celery

celery = Celery("astro_celery")
celery.config_from_object("Celery.config")
