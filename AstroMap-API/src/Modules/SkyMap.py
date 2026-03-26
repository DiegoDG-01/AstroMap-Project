# Get time and location
import logging
from datetime import datetime
from geopy import Nominatim
from timezonefinder import TimezoneFinder
from pytz import timezone, utc

# matplotlib to help display our star map
import matplotlib.pyplot as plt

# skyfield for load datasets and star data
from skyfield.data import hipparcos
from skyfield.api import Star, load, wgs84
from skyfield.projections import build_stereographic_projection

# Libraries to help us create the star map and save it
import random
from pathlib import Path
from os.path import exists
from .Cloudflare import cloudflare
from PIL import Image, ImageFont, ImageDraw
from os import getcwd, chdir, walk, sep, remove
from Settings.config import settings

# Import database and models
from Models.map import Map as MapModel
from Models.frequency_search import FrequencySearch as FrequencySearchModel

# Import celery
from Celery.celery_app import celery

# Cache design
CacheDesign = None
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s"
)


def get_assets():
    cache_design = {}

    pathAssets = str(Path(getcwd() + "/Data/TemplateSkyMap/"))

    # Get type (Base or Circle) First level of folders
    for dirpath, dir_names, filenames in walk(pathAssets):
        current_level = cache_design
        for dir_name in dirpath[len(pathAssets) :].split(sep):
            # avoid create to empty dict
            if dir_name == "":
                continue
            # if content files create list instead of dict
            if filenames:
                current_level = current_level.setdefault(dir_name, [])
            # if not content files create dict to next level
            else:
                current_level = current_level.setdefault(dir_name, {})

        if filenames:  # if not exist folders create list with files
            current_level.extend(sorted(filenames))

    return cache_design


@celery.task(bind=True)
def create(self, user_id, map_id, location, when, design):
    cloud = cloudflare()

    global CacheDesign

    if CacheDesign is None:
        CacheDesign = get_assets()

    root_path = getcwd()
    current_path = getcwd()

    # Sección 1: Preparación inicial y configuración de rutas
    name_sky_map = (
        "sky_map_" + "".join([chr(random.randint(97, 122)) for _ in range(10)]) + ".png"
    )
    save_path = Path(root_path, "Media", "SkyMaps", name_sky_map)
    skyfield_files_path = Path(root_path, "Data", "SkyfieldFiles")
    path_de421 = Path(root_path, "Data", "SkyfieldFiles", "de421.bsp")

    try:
        # Cambiamos al directorio de skyfield para evitar problemas de permisos
        chdir(skyfield_files_path)

        if exists(path_de421):
            de421 = load(str(path_de421))
        else:
            logging.info("File de421.bsp not found, downloading dataset...")
            de421 = load("de421.bsp")

        with load.open(hipparcos.URL) as f:
            stars = hipparcos.load_dataframe(f)
    except Exception as e:
        logging.exception(f"Error to load hipparcos dataset: {e}")
        MapModel.update(status="error").where(MapModel.id == map_id).execute()
        return False
    finally:
        # Restauramos el directorio actual sin importar si hubo error o no
        chdir(current_path)

    try:
        # Sección 3: Procesamiento de ubicación y actualización del caché
        search_cache = FrequencySearchModel.select().where(
            FrequencySearchModel.search == location
        )

        if not search_cache.exists():
            # Obtenemos las coordenadas de la ubicación
            locator = Nominatim(user_agent="AstroMap")
            location_data = locator.geocode(location, timeout=100)

            FrequencySearchModel.create(
                search=location,
                latitude=location_data.latitude,
                longitude=location_data.longitude,
            )
        else:
            FrequencySearchModel.update(
                frequency=FrequencySearchModel.frequency + 1
            ).where(FrequencySearchModel.search == location).execute()
            location_data = search_cache[0]
            location_data.latitude = float(location_data.latitude)
            location_data.longitude = float(location_data.longitude)

        lat, long = location_data.latitude, location_data.longitude

    except Exception as e:
        logging.exception(f"Error to get or update location: {e}")
        MapModel.update(status="error").where(MapModel.id == map_id).execute()
        return False

    try:
        # Sección 4: Conversión de fecha y zona horaria
        dt = datetime.strptime(when, "%Y-%m-%d %H:%M")
        timezone_str = TimezoneFinder().timezone_at(lat=lat, lng=long)
        local = timezone(timezone_str)
        local_dt = local.localize(dt, is_dst=None)
        utc_dt = local_dt.astimezone(utc)

        # Configuración de la posición y proyección para el mapa
        ts = load.timescale()
        t = ts.from_datetime(utc_dt)
        earth = de421["earth"]
        observer = wgs84.latlon(latitude_degrees=lat, longitude_degrees=long).at(t)
        ra, dec, _ = observer.radec()
        center_object = Star(ra=ra, dec=dec)
        center = earth.at(t).observe(center_object)
        projection = build_stereographic_projection(center)

        star_positions = earth.at(t).observe(Star.from_dataframe(stars))
        stars["x"], stars["y"] = projection(star_positions)

    except Exception as e:
        logging.exception(
            f"Error to process date, timezone or stereographic projection: {e}"
        )
        MapModel.update(status="error").where(MapModel.id == map_id).execute()
        return False

    try:
        # Sección 5: Visualización y guardado de la imagen del mapa
        chart_size = 10
        max_star_size = 100
        limiting_magnitude = 10

        bright_stars = stars.magnitude <= limiting_magnitude
        magnitude = stars["magnitude"][bright_stars]

        fig, ax = plt.subplots(figsize=(chart_size, chart_size))
        marker_size = max_star_size * 10 ** (magnitude / -2.5)

        ax.scatter(
            stars["x"][bright_stars],
            stars["y"][bright_stars],
            s=marker_size,
            color=design["Stars"]["Color"],
            marker=".",
            linewidths=0,
            zorder=2,
        )

        horizon = plt.Circle((0, 0), radius=1, transform=ax.transData)
        for col in ax.collections:
            col.set_clip_path(horizon)

        ax.set_xlim(-1, 1)
        ax.set_ylim(-1, 1)
        plt.axis("off")
        plt.savefig(save_path, transparent=True, bbox_inches="tight", dpi=300)

    except Exception as e:
        logging.exception(f"Error to create and save sky map: {e}")
        MapModel.update(status="error").where(MapModel.id == map_id).execute()
        return False

    try:
        # Sección 6: Composición final de la imagen y guardado final
        font = ImageFont.truetype(
            str(Path(root_path + "/Data/Fonts/OpenSans-Italic.ttf")), 30
        )

        background = Image.open(
            str(
                Path(
                    root_path
                    + f"/Data/TemplateSkyMap/Base/{design['Base']['Color']}/{CacheDesign['Base'][design['Base']['Color']][design['Base']['Selected']]}"
                )
            )
        )
        circle = Image.open(
            str(
                Path(
                    root_path
                    + f"/Data/TemplateSkyMap/Circles/{design['Circle']['Color']}/{CacheDesign['Circles'][design['Circle']['Color']][design['Circle']['Selected']]}"
                )
            )
        )

        skymap = Image.open(save_path)
        skymap = skymap.resize((skymap.width // 2, skymap.height // 2))

        new_image = Image.new("RGB", (background.width, background.height))
        position_x = background.width // 2 - skymap.width // 2
        position_y = background.height // 7

        new_image.paste(background, (0, 0))
        new_image.paste(skymap, (position_x, position_y), skymap)
        new_image.paste(circle, (0, 0), circle)

        draw = ImageDraw.Draw(new_image)
        _, _, loc_width, _ = draw.textbbox((0, 0), location, font=font)
        _, _, when_width, _ = draw.textbbox((0, 0), when, font=font)

        draw.text(
            (background.width // 2 - loc_width // 2, background.height - 300),
            location,
            fill=design["Text"]["Color"],
            font=font,
        )
        draw.text(
            (background.width // 2 - when_width // 2, background.height - 245),
            when,
            fill=design["Text"]["Color"],
            font=font,
        )

        new_image.save(save_path, format="PNG")

    except Exception as e:
        logging.exception(f"Error in the final composition of the image: {e}")
        MapModel.update(status="error").where(MapModel.id == map_id).execute()
        return False

    try:
        # Sección 7: Actualización de base de datos y carga en la nube
        MapModel.update(
            url=f"{settings.url_bucket}/{user_id}/Maps/{name_sky_map}", status="created"
        ).where(MapModel.id == map_id).execute()

        if cloud.upload(user_id, save_path, name_sky_map):
            remove(save_path)
            result = True
        else:
            result = False

    except Exception as e:
        logging.exception(f"Error to upload the map for the cloud: {e}")
        result = False

    return result
