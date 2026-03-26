import httpx
import json
from os import getenv

from rest_framework import viewsets
from rest_framework.response import Response

URL_API = f"http://{getenv('IP-Server')}/satellites/"

CACHE = None

class SatelliteViewSet(viewsets.ViewSet):
    def list(self, request):
        try:
            satellites = httpx.get(URL_API + "tle")

            if satellites.status_code == 200:
                satellites = json.loads(satellites.content.decode('utf-8'))

                return Response(satellites, status=200)
            else:
                return Response({
                    'message': 'Fail to get satellite data'
                }, status=satellites.status_code)

        except httpx.TimeoutException as err:
            return Response({
                'message': 'Timeout error'
            }, status=408)

    def retrieve(self, request, pk=None):
        satellite = httpx.get(URL_API + "tle/" + str(pk))

        if satellite.status_code == 200:
            satellite = json.loads(satellite.content.decode('utf-8'))
            return Response(satellite[0], status=200)
        else:
            return Response({
                'message': 'Fail to get satellite data'
            }, status=satellite.status_code)