"""
Admin M08 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.admin import BaseModelAdmin

from .models import (
    EvolutionAppareilInstance,
    EvolutionAppareilTemplate,
    EvolutionInstance,
    EvolutionSigneCocherInstance,
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterInstance,
    EvolutionSigneCompleterTemplate,
    EvolutionTemplate,
    EvolutionTempsInstance,
    EvolutionTempsTemplate,
)

# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC ÉVOLUTION                                            ║
# ╚════════════════════════════════════════════════════════════╝

class EvoSigneCocherTInline(admin.TabularInline):
    model = EvolutionSigneCocherTemplate
    extra = 1
    fields = ("nom", "ordre", "description")


class EvoSigneCompleterTInline(admin.TabularInline):
    model = EvolutionSigneCompleterTemplate
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class EvoTempsTInline(admin.StackedInline):
    model = EvolutionTempsTemplate
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class EvoAppareilTInline(admin.StackedInline):
    model = EvolutionAppareilTemplate
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(EvolutionTemplate)
class EvolutionTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "patient", "hospitalisation", "version", "est_actif")
    list_filter = ("est_actif",)
    search_fields = ("patient__nom", "patient__prenom")
    inlines = [EvoAppareilTInline]


@admin.register(EvolutionAppareilTemplate)
class EvolutionAppareilTemplateAdmin(BaseModelAdmin):
    list_display = ("appareil", "template", "ordre")
    inlines = [EvoTempsTInline]


@admin.register(EvolutionTempsTemplate)
class EvolutionTempsTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil_template", "ordre")
    inlines = [EvoSigneCocherTInline, EvoSigneCompleterTInline]


@admin.register(EvolutionInstance)
class EvolutionInstanceAdmin(BaseModelAdmin):
    list_display = ("template", "patient", "hospitalisation", "date_heure", "statut")
    list_filter = ("statut",)
    readonly_fields = ("date_heure",)


@admin.register(EvolutionSigneCompleterInstance)
class EvolutionSigneCompleterInstanceAdmin(BaseModelAdmin):
    list_display = ("signe_template", "valeur_affichee", "temps_instance")
    readonly_fields = (
        "temps_instance", "signe_template", "valeur_texte",
        "valeur_nombre", "valeur_choix", "unite", "date_heure",
    )

    @admin.display(description="Valeur")
    def valeur_affichee(self, obj):
        return obj.valeur_affichee


admin.site.register(
    [
        EvolutionSigneCocherTemplate,
        EvolutionSigneCompleterTemplate,
        EvolutionAppareilInstance,
        EvolutionTempsInstance,
        EvolutionSigneCocherInstance,
    ],
    BaseModelAdmin,
)


