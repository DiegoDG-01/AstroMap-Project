enable_utc = True
task_serializer = "json"
result_serializer = "json"
broker_url = "redis://redis:6379/0"
result_backend = "redis://redis:6379/0"
imports = (
    "Modules.SkyMap",
    "Celery.tasks",
)
broker_connection_retry_on_startup = True
