from rest_framework import serializers
from twitch.service import get_game, get_streamer
from users.models import Preference, User

class UserSerializer(serializers.ModelSerializer): # Builds the fields and validations from the model
    class Meta:
        model = User
        fields = ["id", "username", "email", "age"]

class PreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Preference
        fields = ["id", "type", "name"]

    def validate(self, data): # Runs after the validation of each field
        # Check that the streamer/game really exists on Twitch and keep its official name
        if data["type"] == Preference.Type.STREAMER:
            data["name"] = get_streamer(data["name"])["login"]
        else:
            data["name"] = get_game(data["name"])["name"]

        user = self.context["user"] # Sent by the view
        if user.preferences.filter(**data).exists():
            raise serializers.ValidationError("This user already has this preference.", code="unique")
        return data
