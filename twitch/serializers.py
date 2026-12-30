from rest_framework import serializers

# Only used to describe the responses in /docs

class StreamSerializer(serializers.Serializer):
    title = serializers.CharField()
    game_name = serializers.CharField()
    viewer_count = serializers.IntegerField()

class StreamerSerializer(serializers.Serializer):
    login = serializers.CharField()
    display_name = serializers.CharField()
    is_live = serializers.BooleanField()
    stream = StreamSerializer(allow_null=True)

class GameSerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()
