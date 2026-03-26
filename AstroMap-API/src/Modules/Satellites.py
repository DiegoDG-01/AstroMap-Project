import json
import httpx
import logging
import datetime
from typing import Any
from fastapi import status
from Settings.config import settings
from peewee import IntegrityError, OperationalError, ProgrammingError
from Models.satellite import Satellite as SatelliteModel

logger = logging.getLogger("Modules.Satellites")


class API:
    @staticmethod
    def get_tle_data_by_name(name: str) -> dict[str, Any]:
        try:
            satellites = SatelliteModel.select(
                SatelliteModel.name,
                SatelliteModel.info,
                SatelliteModel.tle_line_1,
                SatelliteModel.tle_line_2,
            ).where(SatelliteModel.name == name)
        except (IntegrityError, OperationalError, ProgrammingError) as e:
            logger.error(e)
            return {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "error": True,
                "detail": "Error to comunicate with the API server",
            }

        if not satellites.exists():
            return {
                "status_code": status.HTTP_404_NOT_FOUND,
                "error": True,
                "detail": "Satellite not found",
            }

        return {
            "data": list(satellites.dicts())[0],
            "status_code": status.HTTP_200_OK,
            "error": False,
        }

    def get_all_tle_data(self) -> dict[str, Any]:
        satellites = SatelliteModel.select(SatelliteModel.id, SatelliteModel.name)

        if not satellites.exists():
            if not self.update_tle():
                logger.info(
                    "Error to comunicate with the TinyGS API server to update the TLE"
                )
                return {
                    "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                    "error": True,
                    "detail": "Error to comunicate with the API server",
                }
            satellites = SatelliteModel.select(SatelliteModel.id, SatelliteModel.name)

            if not satellites.exists():
                logger.info("Try to update the TLE again but it was not possible")
                return {
                    "status_code": status.HTTP_204_NO_CONTENT,
                    "error": True,
                    "detail": "Satellites not found",
                }

        return {
            "data": list(satellites.dicts()),
            "status_code": status.HTTP_200_OK,
            "error": False,
        }

    def update_tle(self) -> bool:
        total_rows = SatelliteModel.select().count()
        response = httpx.get(settings.url_tle_tinygs)

        if response.status_code == 200:
            raw_data = str(response.content, "utf-8").split("\n")
            blocks = int(len(raw_data) / 3)

            for i in range(0, blocks):
                try:
                    if total_rows > 0:
                        SatelliteModel.update(
                            name=raw_data[i * 3],
                            tle_line_1=raw_data[i * 3 + 1],
                            tle_line_2=raw_data[i * 3 + 2],
                            datetime=datetime.datetime.now(),
                        ).where(SatelliteModel.name == raw_data[i * 3]).execute()
                    else:
                        SatelliteModel.create(
                            name=raw_data[i * 3],
                            tle_line_1=raw_data[i * 3 + 1],
                            tle_line_2=raw_data[i * 3 + 2],
                            datetime=datetime.datetime.now(),
                        )
                except (IntegrityError, OperationalError, ProgrammingError) as e:
                    logger.error(e)
                except Exception as e:
                    logger.error(e)

            if not self.update_desc_for_satellite():
                logger.info("TLE description not updated")
            return True
        else:
            logger.info(
                f"Error to comunicate with the API server: {response.content.decode('utf-8')}"
            )
            return False

    @staticmethod
    def update_desc_for_satellite():
        errors = 0

        satellites_names = [
            satellite.name for satellite in SatelliteModel.select(SatelliteModel.name)
        ]

        if not satellites_names:
            return False

        for name in satellites_names:
            try:
                response = httpx.get(settings.url_api_tinygs + str(name))

                if response.status_code == 200:
                    response = json.loads(response.content.decode("utf-8"))

                    if not response.get("description"):
                        errors += 1
                        logger.info(f"Description not found for {name} satellite")
                        continue

                    SatelliteModel.update(info=response["description"]).where(
                        SatelliteModel.name == name
                    ).execute()
            except json.JSONDecodeError as exc:
                errors += 1
                logger.info(f"Error to decode the response for {name} | Error: {exc}")
            except TimeoutError as exc:
                errors += 1
                logger.info(
                    f"Timeout while retrieving the description for {name} | Error: {exc}"
                )
            except httpx.HTTPError as error:
                errors += 1
                logger.error(f"Error to comunicate with the API server: {error}")
            except Exception as exc:
                errors += 1
                logger.error(
                    f"Unexpected error to get the description for {name} | Error: {exc}"
                )

        return True
