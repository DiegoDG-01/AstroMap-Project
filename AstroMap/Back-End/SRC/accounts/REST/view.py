from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema

from accounts.REST.serializers import CustomUserSerializer, LogoutSerializer

from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import ValidationError


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    @extend_schema(
        request=LogoutSerializer,
        responses={205: None, 400: {"detail": "Token inválido o ya expirado"}}
    )
    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            print(e)
            raise ValidationError({"detail": "Token inválido o ya expirado"})


class MeView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CustomUserSerializer  # ✅ necesario para Spectacular

    # noinspection PyMethodMayBeStatic
    @extend_schema(responses=CustomUserSerializer)
    def get(self, request):
        serializer = CustomUserSerializer(request.user)
        return Response(serializer.data)

    # noinspection PyMethodMayBeStatic
    def patch(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # noinspection PyMethodMayBeStatic
    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save()
        return Response(status=204)
