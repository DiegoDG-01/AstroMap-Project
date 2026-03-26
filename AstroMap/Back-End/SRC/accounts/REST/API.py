from rest_framework.views import APIView, Response

from accounts.REST.serializers import UserSerializer
from accounts.models import User

# Authentication and permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import authentication_classes, permission_classes


@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
class UserAPIView(APIView):
    def get(self, request):
        # get only this user
        users = User.objects.filter(id=request.user.id)
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)