from rest_framework import viewsets
from rest_framework.response import Response

from ..Modules.nasaAPI import nasaAPI as api


class ApodViewSet(viewsets.ViewSet):
    def list(self, request):
        nasaAPI = api()
        apod = nasaAPI.get_apod()
        if apod is None:
            return Response({"error": "NASA API is not available"}, status=503)
        return Response(apod, status=200)

    def retrieve(self, request, pk=None):
        return self.list(request)
