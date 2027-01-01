from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Adherent, Auteur, Emprunt, Livre


class BibliothequeTests(TestCase):
    def setUp(self):
        self.livre = Livre.objects.create(isbn="1", titre="Django", annee=2024, exemplaires=2)
        self.livre.auteurs.add(Auteur.objects.create(nom="Alpha"), Auteur.objects.create(nom="Alphonse"))
        self.a1 = Adherent.objects.create(matricule="E1", nom="Un", email="un@example.com")
        self.a2 = Adherent.objects.create(matricule="E2", nom="Deux", email="deux@example.com")
        self.a3 = Adherent.objects.create(matricule="E3", nom="Trois", email="trois@example.com")

    def test_emprunt_refuse_sans_exemplaire(self):
        Emprunt.objects.create(livre=self.livre, adherent=self.a1)
        Emprunt.objects.create(livre=self.livre, adherent=self.a2)
        with self.assertRaises(ValidationError):
            Emprunt(livre=self.livre, adherent=self.a3).full_clean()

    def test_double_emprunt_refuse_par_la_base(self):
        Emprunt.objects.create(livre=self.livre, adherent=self.a1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Emprunt.objects.create(livre=self.livre, adherent=self.a1)

    def test_retour_libere_un_exemplaire(self):
        emprunt = Emprunt.objects.create(livre=self.livre, adherent=self.a1)
        self.assertEqual(self.livre.exemplaires_libres(), 1)
        emprunt.date_retour = timezone.localdate()
        emprunt.save()
        self.assertEqual(self.livre.exemplaires_libres(), 2)

    def test_retard(self):
        hier = timezone.localdate() - timedelta(days=1)
        self.assertTrue(Emprunt(livre=self.livre, adherent=self.a1, date_prevue=hier).en_retard)
        self.assertFalse(Emprunt(livre=self.livre, adherent=self.a1).en_retard)

    def test_liste_et_recherche(self):
        Emprunt.objects.create(livre=self.livre, adherent=self.a1)
        # "Alph" correspond aux deux auteurs : le livre doit sortir une fois, avec 1 libre.
        reponse = self.client.get(reverse("bibliotheque:livre-liste"), {"q": "Alph"})
        self.assertEqual([l.libres for l in reponse.context["livres"]], [1])
        self.assertContains(self.client.get("/", {"q": "zzz"}), "Aucun livre trouvé")

    def test_catalogue_trie_par_titre(self):
        Livre.objects.create(isbn="2", titre="Algorithmique", annee=2020)
        titres = [l.titre for l in self.client.get("/").context["livres"]]
        self.assertEqual(titres, ["Algorithmique", "Django"])

    def test_detail_et_404(self):
        self.assertContains(self.client.get(f"/livres/{self.livre.pk}/"), "2 sur 2")
        self.assertEqual(self.client.get("/livres/999/").status_code, 404)

    def test_middleware_ajoute_la_duree(self):
        self.assertIn("X-Duree-Ms", self.client.get("/"))

    def test_api_lecture_seule(self):
        donnees = self.client.get("/api/livres/").json()
        self.assertEqual(donnees["results"][0]["libres"], 2)
        self.assertEqual(self.client.post("/api/livres/", {}).status_code, 405)

    def test_admin_protege(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)
