from django.urls import path
from .REST.API import UserAPIView

urlpatterns = [
    path('', UserAPIView.as_view(), name='users'),
]
