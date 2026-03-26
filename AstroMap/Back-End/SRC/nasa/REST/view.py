from rest_framework.response import Response
from rest_framework.views import APIView
from nasa.REST.serializer import ApodSerializer
from drf_spectacular.utils import extend_schema

from nasa.Modules.nasaAPI import nasaAPI


class ApodAPIView(APIView):
    @extend_schema(responses=ApodSerializer)
    def get(self, request):
        api = nasaAPI()
        apod = api.get_apod()
        if apod is None:
            return Response({"error": "NASA API is not available"}, status=503)
        return Response(apod, status=200)
