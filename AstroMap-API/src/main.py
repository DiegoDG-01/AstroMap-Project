# Description: Main file for the FastAPI server
# Author: Diego Dominguez Garcia
# Date: 2023-03-17

# Main imports for FastAPI
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from Router import User, SkyMap, Satellites

# Import for status codes
from starlette import status
from contextlib import asynccontextmanager

# Import db and models
from database import db
from Models.map import Map
from Models.satellite import Satellite
from Models.frequency_search import FrequencySearch

import logging

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if db.is_closed():
        db.connect()

    db.create_tables([Map, Satellite, FrequencySearch])
    # Puedes ejecutar cualquier otra inicialización necesaria
    yield
    # Shutdown: Cierre de conexiones y limpieza de recursos
    if not db.is_closed():
        db.close()


app = FastAPI(
    title="AstroMap API",
    version="0.1.0",
    description="API for creating SkyMaps",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)

# Routers
app.include_router(User.router)
app.include_router(SkyMap.router)
app.include_router(Satellites.router)

@app.get("/")
async def root():
    return RedirectResponse(url="/health", status_code=status.HTTP_303_SEE_OTHER)


@app.get("/health")
async def health():
    return {"status": "OK"}
