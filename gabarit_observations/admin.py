"""
Admin M08 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.admin import BaseModelAdmin

from .models import (
    GabaritAppareil,
    GabaritSigneCocher,
    GabaritSigneCompleter,
    GabaritTemplate,
    GabaritTemps,
)

# ---------- Gabarits ----------

class GabaritSigneCocherInline(admin.TabularInline):
    model = GabaritSigneCocher
    extra = 1
    fields = ("nom", "ordre", "description")


class GabaritSigneCompleterInline(admin.TabularInline):
    model = GabaritSigneCompleter
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class GabaritTempsInline(admin.StackedInline):
    model = GabaritTemps
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class GabaritAppareilInline(admin.StackedInline):
    model = GabaritAppareil
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(GabaritTemplate)
class GabaritTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "categorie", "est_actif", "nb_appareils", "actions_export")
    list_filter = ("categorie", "est_actif")
    search_fields = ("nom", "description")
    inlines = [GabaritAppareilInline]

    @admin.display(description="Appareils")
    def nb_appareils(self, obj):
        return obj.appareils.count()

    @admin.display(description="Export")
    def actions_export(self, obj):
        return format_html(
            '<a class="button" href="{}">JSON</a>',
            reverse("observations_bulk:export_gabarit_json", args=[obj.pk]),
        )


@admin.register(GabaritAppareil)
class GabaritAppareilAdmin(BaseModelAdmin):
    list_display = ("appareil", "gabarit", "ordre")
    list_filter = ("appareil", "gabarit__categorie")
    inlines = [GabaritTempsInline]


@admin.register(GabaritTemps)
class GabaritTempsAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil", "ordre")
    list_filter = ("nom",)
    inlines = [GabaritSigneCocherInline, GabaritSigneCompleterInline]


admin.site.register([GabaritSigneCocher, GabaritSigneCompleter], BaseModelAdmin)

