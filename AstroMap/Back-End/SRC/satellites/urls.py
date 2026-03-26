from rest_framework import routers
from .REST.API import SatelliteViewSet

router = routers.DefaultRouter()
router.register('', SatelliteViewSet, basename='satellites')

urlpatterns = router.urls