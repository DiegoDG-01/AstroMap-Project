from celery import Celery

celery = Celery("astro_beat")
celery.config_from_object("Celery.beat_config")
