from django.contrib import admin

from .models import Adherent, Auteur, Emprunt, Livre

admin.site.site_header = "Administration de la bibliothèque"


@admin.register(Auteur)
class AuteurAdmin(admin.ModelAdmin):
    list_display = ("nom", "pays")
    search_fields = ("nom",)


@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ("titre", "isbn", "annee", "exemplaires", "exemplaires_libres")
    search_fields = ("titre", "isbn")
    filter_horizontal = ("auteurs",)


@admin.register(Adherent)
class AdherentAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "email")
    search_fields = ("matricule", "nom")


@admin.register(Emprunt)
class EmpruntAdmin(admin.ModelAdmin):
    list_display = ("livre", "adherent", "date_emprunt", "date_prevue", "date_retour", "retard")
    list_filter = ("date_emprunt",)
    list_select_related = ("livre", "adherent")

    @admin.display(boolean=True, description="En retard")
    def retard(self, emprunt):
        return emprunt.en_retard
