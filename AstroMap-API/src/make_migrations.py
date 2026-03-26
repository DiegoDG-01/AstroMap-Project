from dotenv import load_dotenv

load_dotenv()

from database import database
from peewee_migrate import Router

router = Router(database)

name_migration = input("Name of migration: ")

# Create migration
router.create(name_migration)
