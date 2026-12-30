from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView
from twitch.serializers import GameSerializer, StreamerSerializer
from twitch.service import get_game, get_streamer, get_streamers
from users.models import Preference, User

@extend_schema(tags=["Twitch"])
class StreamerView(APIView):
    "Streamer info and current stream."

    @extend_schema(responses=StreamerSerializer)
    def get(self, request, login):
        return Response(get_streamer(login))

@extend_schema(tags=["Twitch"])
class GameView(APIView):
    "Game info."

    @extend_schema(responses=GameSerializer)
    def get(self, request, name):
        return Response(get_game(name))

@extend_schema(tags=["Twitch"])
class UserStreamersView(APIView):
    "Live status of the user's favorite streamers."

    @extend_schema(responses=StreamerSerializer(many=True))
    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        logins = user.preferences.filter(type=Preference.Type.STREAMER).values_list("name", flat=True) # Only the names
        return Response(get_streamers(list(logins)))
