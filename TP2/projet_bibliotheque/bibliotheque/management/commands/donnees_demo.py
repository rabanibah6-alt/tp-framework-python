from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from bibliotheque.models import Adherent, Auteur, Emprunt, Livre

LIVRES = [
    ("9990000000011", "Bases de données relationnelles", 2019, 3, ["Auteur Alpha"]),
    ("9990000000028", "Algorithmique pas à pas", 2021, 1, ["Auteur Beta"]),
    ("9990000000035", "Réseaux et protocoles", 2018, 2, ["Auteur Alpha", "Auteur Gamma"]),
    ("9990000000042", "Python pour les systèmes d'information", 2024, 4, ["Auteur Gamma"]),
]


class Command(BaseCommand):
    help = "Charge des données entièrement fictives"

    def handle(self, *args, **options):
        for isbn, titre, annee, nombre, auteurs in LIVRES:
            livre, _ = Livre.objects.get_or_create(
                isbn=isbn, defaults={"titre": titre, "annee": annee, "exemplaires": nombre}
            )
            livre.auteurs.set([Auteur.objects.get_or_create(nom=nom)[0] for nom in auteurs])
        for i in (1, 2):
            Adherent.objects.get_or_create(
                matricule=f"E000{i}",
                defaults={"nom": f"Étudiant Test {i}", "email": f"etudiant{i}@example.com"},
            )
        jour = timezone.localdate()
        Emprunt.objects.get_or_create(
            livre=Livre.objects.get(isbn="9990000000028"),
            adherent=Adherent.objects.get(matricule="E0001"),
            defaults={"date_emprunt": jour - timedelta(days=20), "date_prevue": jour - timedelta(days=6)},
        )
        Emprunt.objects.get_or_create(
            livre=Livre.objects.get(isbn="9990000000011"),
            adherent=Adherent.objects.get(matricule="E0002"),
        )
        self.stdout.write(self.style.SUCCESS("Données de démonstration chargées."))
