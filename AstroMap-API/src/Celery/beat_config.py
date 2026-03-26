from os import getcwd
from pathlib import Path
from celery.schedules import crontab

enable_utc = True
task_serializer = "json"
result_serializer = "json"
broker_url = "redis://localhost:6379/0"
result_backend = "redis://localhost:6379/0"
beat_schedule_filename = str(Path(getcwd() + "/Data/Database/celery_beats_schedule"))
beat_schedule = {
    "delete_downloaded_skymaps": {
        "task": "Celery.tasks.delete_downloaded_skymaps",
        "schedule": crontab(day_of_week="0"),
    },
    "update_satellite_data": {
        "task": "Celery.tasks.update_satellites_info",
        "schedule": crontab(minute="*"),
    },
}
