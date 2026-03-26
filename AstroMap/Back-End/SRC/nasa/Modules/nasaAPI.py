import time
import httpx
import logging
from os import getenv


class nasaAPI:

    URL_Base = 'https://api.nasa.gov/'
    Cache = {
        'APOD': {
            'date': None,
            'data': None
        },
    }

    # Astronomy Picture of the Day
    def get_apod(self):

        try:
            if self.Cache['APOD']['data'] is not None and time.time() - self.Cache['APOD']['date'] < 24 * 60 * 60:
                return self.Cache['APOD']['data']
            else:
                url = self.URL_Base + 'planetary/apod'
                params = {'api_key': getenv('NASA_API_KEY')}

                response = httpx.get(url, params=params)

                if response.status_code == 200:

                    self.Cache['APOD']['date'] = time.time()
                    self.Cache['APOD']['data'] = response.json()

                    return self.Cache['APOD']['data']
                else:
                    return None
        # Exception handling from httpx
        except httpx.HTTPError as exc:
            logging.error(f"Nasa.get_APOD() failed with HTTP error: {exc}")
            return None

        except Exception as exc:
            logging.error(f"Nasa.get_APOD() failed with error: {exc}")
            return None
