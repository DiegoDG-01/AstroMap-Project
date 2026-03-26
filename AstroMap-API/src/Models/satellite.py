from peewee import Model, CharField, TextField, DateTimeField, AutoField
from database import db
import datetime


class Satellite(Model):
    id = AutoField(primary_key=True)
    name = CharField()
    tle_line_1 = CharField()
    tle_line_2 = CharField()
    info = TextField()
    datetime = DateTimeField(default=datetime.datetime.now)

    class Meta:
        database = db
        table_name = "satellites"
