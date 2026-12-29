from rest_framework.routers import SimpleRouter
from users.views import UserViewSet

router = SimpleRouter(trailing_slash=False) # Same URLs as the previous task, without a final slash
router.register("users", UserViewSet)

urlpatterns = router.urls
