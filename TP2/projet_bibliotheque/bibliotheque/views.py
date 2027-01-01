from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Livre


class LivreListe(ListView):
    template_name = "bibliotheque/livre_liste.html"
    context_object_name = "livres"

    def get_queryset(self):
        livres = Livre.objects.avec_disponibilite().prefetch_related("auteurs")
        recherche = self.request.GET.get("q", "").strip()
        if recherche:
            # Sous-requête : la jointure sur les auteurs fausserait sinon le comptage.
            trouves = Livre.objects.filter(
                Q(titre__icontains=recherche) | Q(auteurs__nom__icontains=recherche)
            )
            livres = livres.filter(pk__in=trouves.values("pk"))
        return livres

    def get_context_data(self, **kwargs):
        return super().get_context_data(q=self.request.GET.get("q", ""), **kwargs)


class LivreDetail(DetailView):
    template_name = "bibliotheque/livre_detail.html"
    context_object_name = "livre"

    def get_queryset(self):
        return Livre.objects.avec_disponibilite().prefetch_related("auteurs")
