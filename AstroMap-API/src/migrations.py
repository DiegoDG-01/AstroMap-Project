import shutil
from dotenv import load_dotenv

load_dotenv()

from os import path, listdir, getcwd
from database import database
from peewee_migrate import Router

counter = 1

# router = Router(database, migrate_dir='migrations')
# router.rollback()


# Show all migrations
ruta_carpeta = getcwd() + "/migrations/all"
ruta_para_migraciones = getcwd() + "/migrations/"

if path.isdir(ruta_carpeta):
    archivos = listdir(ruta_carpeta)
else:
    print("La ruta especificada no es una carpeta valida.")
    exit(1)

print("Migraciones encontradas: ")
for files in archivos:
    print(f"{counter} - {files[4:-3]}")
    counter += 1

print(len(archivos) + 1, "- Last migration")
print(len(archivos) + 2, "- Run all migrations")


# Select the migration to run or run all
migration_selected = int(input("Migration to run: "))

if migration_selected == len(archivos) + 2:
    router = Router(database, migrate_dir="migrations/all")
    router.run()
elif migration_selected == len(archivos) + 1:
    router = Router(database, migrate_dir="migrations")
    shutil.copy(ruta_carpeta + "/" + archivos[-1], ruta_para_migraciones)
    router.run()
else:
    print("FUNCION NO IMPLEMENTADA")
