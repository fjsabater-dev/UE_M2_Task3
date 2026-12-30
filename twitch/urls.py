from django.urls import path
from twitch.views import GameView, StreamerView, UserStreamersView

urlpatterns = [
    path("twitch/streamers/<str:login>", StreamerView.as_view(), name="twitch-streamer"),
    path("twitch/games/<str:name>", GameView.as_view(), name="twitch-game"),
    path("users/<int:user_id>/streamers", UserStreamersView.as_view(), name="user-streamers"),
]
