from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # REST API URLs for NASA API
    path('api/v1.0/nasa/', include('nasa.urls')),
    # REST API URLs for User Account
    path('api/v1.0/users/', include('accounts.urls')),
    # REST API URLs for SkyMap
    path('api/v1.0/skymaps/', include('skymaps.urls')),
    # REST API URLs for Satellites
    path('api/v1.0/satellites/', include('satellites.urls')),
    # URL for djoser
    path('api/v1.0/auth/', include('djoser.urls')),
    # Authentication with djoser and JWT
    path('api/v1.0/auth/', include('djoser.urls.jwt')),

]
