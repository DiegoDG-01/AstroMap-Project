# Autor: Diego DG
# Basic REST API for the Map model
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.views import Response, APIView

# Authentication and permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import authentication_classes, permission_classes

# Models and serializers
from skymaps.models import Map
from skymaps.REST.serializers import MapSerializer

from skymaps.Modules.schema import schema
from jsonschema import validate, ValidationError

# Modules
from ..Modules.SkyMap import SkyMap

# Other
import uuid
from random import randint
from django.shortcuts import get_object_or_404


class MapAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = MapSerializer  # ✅ esta línea es obligatoria

    @extend_schema(responses=MapSerializer(many=True))
    def get(self, request):
        update_urls = False
        get_maps = Map.objects.order_by('-date').filter(user_id=request.user.id)

        skymap = SkyMap()

        for map in get_maps:
            if map.status_code == "in_progress":
                update_urls = True
                skymap.check_status(Map_UID=str(map.map_uid))

        if update_urls:
            get_maps = Map.objects.filter(user_id=request.user.id)

        serializer = MapSerializer(get_maps, many=True)

        return Response(serializer.data)

    @extend_schema(request=MapSerializer)
    def post(self, request):
        try:
            validate(instance=request.data, schema=schema)
        except ValidationError as e:
            return Response(e.message, status=400)

        skymap = SkyMap()
        Design = request.data
        mapUUID = str(uuid.uuid4())
        user = str(request.user.uuid)
        Location = request.data["Location"]
        When = request.data["Date"] + " " + request.data["Time"]
        name_sky_map = "sky_map_" + ''.join([chr(randint(97, 122)) for _ in range(10)]) + ".png"

        if skymap.create(user, mapUUID, Location, When, Design):
            Map.objects.create(
                user_id=request.user.id,
                map_uid=mapUUID,
                name=name_sky_map,
                status_code="in_progress",
                location=Location,
                visualization_date=When,
            )
            return Response({"message": "Map created successfully"}, status=201)

        return Response({"message": skymap.get_error()}, status=500)


class MapDetailAPIView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = MapSerializer  # ✅ esta línea es obligatoria

    @extend_schema(responses=MapSerializer)
    def get(self, request, pk):
        map = get_object_or_404(Map.objects.all(), pk=pk)
        serializer = MapSerializer(map)
        return Response(serializer.data)

    def delete(self, request, pk):
        skymap = SkyMap()
        try:
            map = Map.objects.get(map_uid=pk)
            if skymap.delete(pk):
                map.delete()
            return Response({"message": "Map deleted successfully"}, status=200)
        except Map.DoesNotExist:
            return Response({"message": "Map not found"}, status=404)
        except Exception:
            return Response({"message": "Unexpected error"}, status=500)







# @authentication_classes([JWTAuthentication])
# @permission_classes([IsAuthenticated])
# class MapAPIView(viewsets.ViewSet):
#
#     # This variable is used to determine the type of search
#     # lookup_field = 'name'
#     @staticmethod
#     def list(request):
#         update_urls = False
#         get_maps = Map.objects.order_by('-date').filter(user_id=request.user.id)
#
#         skymap = SkyMap()
#
#         for map in get_maps:
#             if map.status_code == "in_progress":
#                 update_urls = True
#                 skymap.check_status(Map_UID=str(map.map_uid))
#
#         if update_urls:
#             get_maps = Map.objects.filter(user_id=request.user.id)
#
#         serializer = MapSerializer(get_maps, many=True)
#
#         return Response(serializer.data)
#
#
#
#     @staticmethod
#     def retrieve(request, pk=None):
#         queryset = Map.objects.all()
#         map = get_object_or_404(queryset, pk=pk)
#         serializer = MapSerializer(map)
#         return Response(serializer.data)
#
#     @staticmethod
#     def create(request):
#         try:
#             validate(instance=request.data, schema=schema)
#         except ValidationError as e:
#             return Response(e.message, status=400)
#
#         skymap = SkyMap()
#         Design = request.data
#         mapUUID = str(uuid.uuid4())
#         user = str(request.user.uuid)
#         Location = request.data["Location"]
#         When = request.data["Date"] + " " + request.data["Time"]
#
#         name_sky_map = "sky_map_" + ''.join([chr(randint(97, 122)) for _ in range(10)]) + ".png"
#
#         if skymap.create(user, mapUUID, Location, When, Design):
#             Map.objects.create(user_id=request.user.id, map_uid=mapUUID, name=name_sky_map, status_code="in_progress",
#                                location=Location, visualization_date=When, )
#
#             return Response({"message": "Map created successfully"}, status=201)
#         else:
#             return Response({"message": skymap.get_error()}, status=500)
#
#     @staticmethod
#     def delete(request, pk):
#         skymap = SkyMap()
#
#         try:
#             map = Map.objects.get(map_uid=pk)
#             # Delete from API
#             if skymap.delete(pk):
#                 # Delete from Local database
#                 map.delete()
#
#             return Response({"message": "Map deleted successfully"}, status=200)
#         except Map.DoesNotExist:
#             return Response({"message": "Map not found"}, status=404)
#         except Exception:
#             return Response({"message": "Unexpected error"}, status=500)
