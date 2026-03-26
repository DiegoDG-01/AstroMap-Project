import httpx
import json

from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from utils.exceptions.http import handle_httpx_exception
from satellites.REST.serializers import SatelliteSerializer
from sagittarius.settings.config.env_settings import settings

CACHE = None
URL_API = f"http://{settings.IP_SERVER}/satellites/"


class SatelliteListAPIView(APIView):
    @extend_schema(responses=SatelliteSerializer(many=True))
    def get(self, request):
        try:
            satellites = httpx.get(URL_API + "tle", timeout=100000)
            if satellites.status_code == 200:
                satellites = json.loads(satellites.content.decode('utf-8'))
                return Response(satellites, status=200)
            else:
                return Response({
                    'message': 'Fail to get satellite data'
                }, status=satellites.status_code)
        except Exception as e:
            return handle_httpx_exception(e)


class SatelliteDetailAPIView(APIView):
    @extend_schema(responses=SatelliteSerializer(many=False))
    def get(self, request, name):
        try:
            satellite = httpx.get(URL_API + "tle/" + name)
            if satellite.status_code == 200:
                satellite = json.loads(satellite.content.decode('utf-8'))
                return Response(satellite, status=200)
            else:
                return Response({
                    'message': 'Fail to get satellite data'
                }, status=satellite.status_code)
        except Exception as e:
            return handle_httpx_exception(e)
