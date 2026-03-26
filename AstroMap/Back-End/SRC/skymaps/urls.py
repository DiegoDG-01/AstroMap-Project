from rest_framework.routers import DefaultRouter
from .REST.API import MapAPIView

router = DefaultRouter()
router.register('', MapAPIView, basename='map')

urlpatterns = router.urls