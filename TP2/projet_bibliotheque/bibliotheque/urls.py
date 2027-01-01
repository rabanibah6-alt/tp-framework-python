from django.urls import path

from . import views

app_name = "bibliotheque"
urlpatterns = [
    path("", views.LivreListe.as_view(), name="livre-liste"),
    path("livres/<int:pk>/", views.LivreDetail.as_view(), name="livre-detail"),
]
