from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Count, F, Q
from django.utils import timezone

DUREE_PRET_JOURS = 14


def date_retour_par_defaut():
    return timezone.localdate() + timedelta(days=DUREE_PRET_JOURS)


class Auteur(models.Model):
    nom = models.CharField(max_length=120)
    pays = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class LivreQuerySet(models.QuerySet):
    def avec_disponibilite(self):
        """Ajoute le nombre d'exemplaires libres, calculé par la base de données."""
        en_cours = Count("emprunts", filter=Q(emprunts__date_retour__isnull=True))
        # Le tri de Meta n'est pas appliqué à une requête avec GROUP BY : on le redonne.
        return self.annotate(libres=F("exemplaires") - en_cours).order_by("titre")


class Livre(models.Model):
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    titre = models.CharField(max_length=200)
    annee = models.PositiveIntegerField("année")
    exemplaires = models.PositiveIntegerField(default=1)
    auteurs = models.ManyToManyField(Auteur, related_name="livres")

    objects = LivreQuerySet.as_manager()

    class Meta:
        ordering = ["titre"]

    def __str__(self):
        return self.titre

    def exemplaires_libres(self):
        return self.exemplaires - self.emprunts.filter(date_retour__isnull=True).count()


class Adherent(models.Model):
    matricule = models.CharField(max_length=10, unique=True)
    nom = models.CharField(max_length=120)
    email = models.EmailField(unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "adhérent"

    def __str__(self):
        return f"{self.matricule} - {self.nom}"


class Emprunt(models.Model):
    livre = models.ForeignKey(Livre, on_delete=models.PROTECT, related_name="emprunts")
    adherent = models.ForeignKey(
        Adherent, on_delete=models.PROTECT, related_name="emprunts", verbose_name="adhérent"
    )
    date_emprunt = models.DateField(default=timezone.localdate)
    date_prevue = models.DateField("retour prévu", default=date_retour_par_defaut)
    date_retour = models.DateField("retour réel", null=True, blank=True)

    class Meta:
        ordering = ["-date_emprunt"]
        constraints = [
            models.UniqueConstraint(
                fields=["livre", "adherent"],
                condition=Q(date_retour__isnull=True),
                name="un_seul_emprunt_en_cours_par_livre",
            )
        ]

    def __str__(self):
        return f"{self.livre} / {self.adherent}"

    def clean(self):
        """Règle métier unique, utilisée par l'Admin comme par les formulaires."""
        if self.livre_id and self.pk is None and self.date_retour is None:
            if self.livre.exemplaires_libres() < 1:
                raise ValidationError("Aucun exemplaire disponible pour ce livre.")

    @property
    def en_retard(self):
        return self.date_retour is None and self.date_prevue < timezone.localdate()
