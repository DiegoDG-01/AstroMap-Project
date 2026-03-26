import httpx
import logging
from os import getenv
from pathlib import Path
from django.conf import settings
from ..models import Map as SkyMapModel


class SkyMap:

    def __init__(self):
        self.CACHE = None
        self.URL_API = f"http://{getenv('IP-Server')}/skymap/"
        self.Headers = {"Content-Type": "application/json"}
        self.Error_From_API = ""

        self.root_path = str(settings.BASE_DIR)
        self.save_path = str(Path(self.root_path + '/media/skymaps/'))

    def get_error(self):
        return self.Error_From_API

    def create(self, User_UID, Map_UID, location, when, custom_design=False):

        try:
            data_to_send = {
                "UserID": User_UID,
                "MapUID": Map_UID,
                "Location": location,
                "Date_Time": when,
                "Design": custom_design
            }

            response = httpx.post(self.URL_API + "create", headers=self.Headers, json=data_to_send)

            if response.status_code == 200:
                return True
            else:
                self.Error_From_API = "Error al crear el mapa"
                return False

        except httpx.ConnectError as e:
            self.Error_From_API = "Por el momento el servicio no está disponible"
            logging.error(e)
            return False
        except Exception as e:
            self.Error_From_API = "Error inesperado"
            logging.error(e)
            return False

    def check_status(self, Map_UID):

        try:
            response = httpx.get(self.URL_API + "check_status/" + Map_UID)

            if response.status_code == 200:

                response = response.json()

                if response["status"] == "completed":
                    SkyMapModel.objects.filter(map_uid=Map_UID).update(status_code="completed", url=response["url"])
                    return True
                else:
                    if response["status"] == "in_progress":
                        self.Error_From_API = "in_progress"
                        return False
                    else:
                        self.Error_From_API = "create_map"
                        return False
            else:
                self.Error_From_API = "response"
                return False

        except Exception as e:
            logging.error(e)
            return False

    def delete(self, map_uid):
        try:
            response = httpx.delete(self.URL_API + "delete/" + map_uid, headers=self.Headers)

            if response.status_code == 200:
                return True
            else:
                self.Error_From_API = response.json()["error"]
                return False
        except Exception as e:
            logging.error(e)
            return False