from django.urls import path
from rest_framework.routers import SimpleRouter
from users.views import PreferenceDetailView, PreferenceListView, UserViewSet

router = SimpleRouter(trailing_slash=False) # Same URLs as the previous task, without a final slash
router.register("users", UserViewSet)

urlpatterns = router.urls + [
    path("users/<int:user_id>/preferences", PreferenceListView.as_view(), name="preference-list"),
    path("users/<int:user_id>/preferences/<int:preference_id>", PreferenceDetailView.as_view(), name="preference-detail"),
]
