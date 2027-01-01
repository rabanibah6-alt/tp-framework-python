from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from bibliotheque.api import LivreViewSet

router = DefaultRouter()
router.register("livres", LivreViewSet, basename="api-livre")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("", include("bibliotheque.urls")),
]
