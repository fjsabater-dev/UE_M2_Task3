from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

class RootView(APIView):
    "Welcome to the Twitch Preferences API."

    @extend_schema(exclude=True) # hide it from /docs
    def get(self, request): # One method per HTTP verb
        return Response({
            "name": "Twitch Preferences API",  # API name
            "version": "1.0.0",                # current version
            "documentation": "/docs",          # link to Swagger UI documentation
        })

class HealthView(APIView):
    "Checks the health of the API."

    @extend_schema(
        tags=["Health"],
        responses=inline_serializer(name="Health", fields={"status": serializers.CharField()}), # Response shape shown in /docs
    )
    def get(self, request):
        # returns a JSON response indicating the API is healthy
        return Response({"status": "ok"})
