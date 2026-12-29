from rest_framework import serializers
from users.models import User

class UserSerializer(serializers.ModelSerializer): # Builds the fields and validations from the model
    class Meta:
        model = User
        fields = ["id", "username", "email", "age"]
