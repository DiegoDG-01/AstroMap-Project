import peewee
import logging
from Modules import SkyMap
from datetime import datetime
from Models.map import Map as MapModel
from Schemas.map import Map as MapSchema
from Modules.Cloudflare import cloudflare
from fastapi import APIRouter, Body, HTTPException, status

router = APIRouter(prefix="/skymap", tags=["skymap"])

logger = logging.getLogger("Modules.SkyMap")


@router.post("/create")
async def create(map: MapSchema = Body(...)):
    try:
        New_Map = MapModel.create(user_uuid=map.UserID, map_uuid=map.MapUID)
        ID_Mapa = New_Map.id

        SkyMap.create.delay(
            user_id=map.UserID,
            map_id=ID_Mapa,
            location=map.Location,
            when=datetime.strftime(map.Date_Time, "%Y-%m-%d %H:%M"),
            design=map.Design,
        )

        return {
            "status": "success",
            "message": "El mapa se esta generando",
        }
    except peewee.OperationalError as e:
        logging.error(e)
    except peewee.IntegrityError as e:
        logging.error(e)
        MapModel.update(status="error").where(MapModel.map_uuid == map.MapUID).execute()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Error, el mapa ya existe"
        )
    except Exception as e:
        logging.error(e)
        MapModel.update(status="error").where(MapModel.map_uuid == map.MapUID).execute()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al crear el mapa",
        )


@router.get("/check_status/{map_uid}")
async def check_status(map_uid: str):
    try:
        map = MapModel.get(MapModel.map_uuid == map_uid)

        if map.status == "in_progress":
            return {"status": "in_progress"}
        elif map.status == "error":
            return {"status": "error"}
        else:
            MapModel.update(downloaded=True).where(
                MapModel.map_uuid == map_uid
            ).execute()
            return {
                "status": "completed",
                "url": MapModel.get(MapModel.map_uuid == map_uid).url,
            }
    except MapModel.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Mapa no encontrado"
        )
    except Exception as e:
        logging.error(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error inesperado al comprobar el estado del mapa",
        )


@router.delete("/delete/{map_uid}")
async def delete(map_uid: str):
    cloud = cloudflare()

    try:
        map = MapModel.get(MapModel.map_uuid == map_uid)

        if not cloud.delete(map.user_uuid, map.url[-22:]):
            raise Exception("Not delete from cloud")

        map.delete_instance()

        return {"status": "success", "message": "El mapa se ha eliminado correctamente"}
    except MapModel.DoesNotExist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Mapa no encontrado"
        )
    except Exception as e:
        logging.error(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error inesperado al eliminar el mapa",
        )
