from rest_framework import serializers


class ApodSerializer(serializers.Serializer):
    date = serializers.CharField()
    explanation = serializers.CharField()
    media_type = serializers.CharField()
    service_version = serializers.CharField()
    title = serializers.CharField()
    url = serializers.URLField()
