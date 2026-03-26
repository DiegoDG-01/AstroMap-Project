from peewee import Model, CharField, BooleanField, AutoField
from database import db


class Map(Model):
    id = AutoField(primary_key=True)
    user_uuid = CharField()
    map_uuid = CharField(unique=True)
    url = CharField()
    status = CharField(default="in_progress")
    downloaded = BooleanField(default=False)

    class Meta:
        database = db
        table_name = "maps"
