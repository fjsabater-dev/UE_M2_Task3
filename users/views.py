from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from users.models import Preference, User
from users.serializers import PreferenceSerializer, UserSerializer

@extend_schema(tags=["Users"])
class UserViewSet(ModelViewSet): # Includes list, create, retrieve, update and delete
    "CRUD operations for users."

    queryset = User.objects.all()
    serializer_class = UserSerializer

@extend_schema(tags=["Preferences"])
class PreferenceListView(APIView):
    "List and create the preferences of a user."

    @extend_schema(responses=PreferenceSerializer(many=True))
    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        serializer = PreferenceSerializer(user.preferences.all(), many=True) # many=True: a list of objects
        return Response(serializer.data)

    @extend_schema(request=PreferenceSerializer, responses={201: PreferenceSerializer})
    def post(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        serializer = PreferenceSerializer(data=request.data, context={"user": user})
        serializer.is_valid(raise_exception=True) # Invalid data goes to the exception handler
        serializer.save(user=user)
        return Response(serializer.data, status=201)

@extend_schema(tags=["Preferences"])
class PreferenceDetailView(APIView):
    "Delete a preference of a user."

    @extend_schema(responses={204: None})
    def delete(self, request, user_id, preference_id):
        preference = get_object_or_404(Preference, id=preference_id, user_id=user_id) # It must belong to this user
        preference.delete()
        return Response(status=204)
