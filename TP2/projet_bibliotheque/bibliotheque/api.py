"""API REST en lecture seule (Django REST Framework)."""
from rest_framework import serializers, viewsets

from .models import Livre


class LivreSerializer(serializers.ModelSerializer):
    auteurs = serializers.StringRelatedField(many=True)
    libres = serializers.IntegerField(read_only=True)

    class Meta:
        model = Livre
        fields = ["id", "isbn", "titre", "annee", "auteurs", "exemplaires", "libres"]


class LivreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Livre.objects.avec_disponibilite().prefetch_related("auteurs")
    serializer_class = LivreSerializer
