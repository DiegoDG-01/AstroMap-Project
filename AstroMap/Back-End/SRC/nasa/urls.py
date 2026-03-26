from rest_framework import routers
from .REST.API import ApodViewSet

router = routers.DefaultRouter()
router.register('apod', ApodViewSet, basename='nasa')

urlpatterns = router.urls