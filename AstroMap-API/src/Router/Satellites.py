from Modules import Satellites
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/satellites", tags=["satellites"])
TinyGS = Satellites.API()


@router.get("/tle")
async def get_all_etl_data():
    data = TinyGS.get_all_tle_data()
    if data["error"]:
        raise HTTPException(status_code=data["status_code"], detail=data["detail"])
    return data["data"]


@router.get("/tle/{name}")
async def get_tle_data_by_name(name: str):
    data = TinyGS.get_tle_data_by_name(name)
    if data["error"]:
        raise HTTPException(status_code=data["status_code"], detail=data["detail"])
    return data["data"]
