from peewee import Model, CharField, IntegerField
from database import db


class FrequencySearch(Model):
    search = CharField()
    latitude = CharField()
    longitude = CharField()
    frequency = IntegerField(default=1)

    class Meta:
        database = db
        table_name = "frequency_search"
