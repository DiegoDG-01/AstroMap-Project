import uuid
from django.db import models
from django.conf import settings


# Create your models here.
class Map(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    map_uid = models.UUIDField(editable=False, unique=True)
    name = models.CharField(max_length=200, blank=True)
    url = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=200, null=False)
    visualization_date = models.CharField(max_length=200, null=False)
    status_code = models.CharField(max_length=200, default="in_progress")
    date = models.DateTimeField(auto_now_add=True)

    class meta:
        verbose_name = 'Map'
        verbose_name_plural = 'Maps'
        ordering = ['id']

    def __str__(self):
        return self.name
