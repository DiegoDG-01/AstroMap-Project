import logging
from os import remove
from Modules import Satellites
from Schemas.map import Map as MapModel
from Celery.beat import celery


@celery.task(bind=True)
def delete_downloaded_skymaps(self):
    maps_list = MapModel.select().where(
        (MapModel.downloaded) & (MapModel.status == "created")
    )
    try:
        if maps_list:
            for map in maps_list:
                remove(map.url)
                map.delete_instance()
            return True
        return
    except Exception:
        logging.error(f"Error inesperado al eliminar el mapa antiguo: {map.url}")
        raise Exception("Error inesperado al eliminar los mapas antiguos")


@celery.task(bind=True)
def update_satellites_info(self):
    try:
        TinyGS = Satellites.API()

        if not TinyGS.updateTLE():
            logging.error("TLE Not updated")

        if not TinyGS.updateDescForSatellite():
            logging.error("Description not updated")

        return True
    except Exception:
        logging.error("Error al actualizar la informacion de los satelites")
        return False
