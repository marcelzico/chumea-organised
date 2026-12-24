"""
Admin M08 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from core.admin import BaseModelAdmin

from .models import (
    ObservationAppareilInstance,
    ObservationAppareilTemplate,
    ObservationInstance,
    ObservationSigneCocherInstance,
    ObservationSigneCocherTemplate,
    ObservationSigneCompleterInstance,
    ObservationSigneCompleterTemplate,
    ObservationTemplate,
    ObservationTempsInstance,
    ObservationTempsTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC OBSERVATION INITIALE                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ObsSigneCocherTInline(admin.TabularInline):
    model = ObservationSigneCocherTemplate
    extra = 1
    fields = ("nom", "ordre", "description")


class ObsSigneCompleterTInline(admin.TabularInline):
    model = ObservationSigneCompleterTemplate
    extra = 1
    fields = ("nom", "type_valeur", "options", "unite", "valeur_min", "valeur_max", "ordre")


class ObsTempsTInline(admin.StackedInline):
    model = ObservationTempsTemplate
    extra = 0
    fields = ("nom", "ordre", "description")
    show_change_link = True


class ObsAppareilTInline(admin.StackedInline):
    model = ObservationAppareilTemplate
    extra = 0
    fields = ("appareil", "ordre", "description")
    show_change_link = True


@admin.register(ObservationTemplate)
class ObservationTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "service", "version", "est_actif", "est_par_defaut")
    list_filter = ("service", "est_actif")
    inlines = [ObsAppareilTInline]


@admin.register(ObservationAppareilTemplate)
class ObservationAppareilTemplateAdmin(BaseModelAdmin):
    list_display = ("appareil", "template", "ordre")
    inlines = [ObsTempsTInline]


@admin.register(ObservationTempsTemplate)
class ObservationTempsTemplateAdmin(BaseModelAdmin):
    list_display = ("nom", "appareil_template", "ordre")
    inlines = [ObsSigneCocherTInline, ObsSigneCompleterTInline]


@admin.register(ObservationInstance)
class ObservationInstanceAdmin(BaseModelAdmin):
    list_display = ("template", "patient", "admission", "date_heure", "statut")
    list_filter = ("statut", "template__service")
    readonly_fields = ("date_heure",)


# @admin.register(ObservationSigneCompleterInstance)
# class ObservationSigneCompleterInstanceAdmin(BaseModelAdmin):
#     list_display = ("signe_template", "valeur_affichee", "temps_instance")
#     readonly_fields = (
#         "temps_instance", "signe_template", "valeur_texte",
#         "valeur_nombre", "valeur_choix", "unite", "date_heure",
#     )

#     @admin.display(description="Valeur")
#     def valeur_affichee(self, obj):
#         return obj.valeur_affichee

admin.site.register(ObservationSigneCompleterInstance)

admin.site.register(
    [
        ObservationSigneCocherTemplate,
        ObservationSigneCompleterTemplate,
        ObservationAppareilInstance,
        ObservationTempsInstance,
        ObservationSigneCocherInstance,
    ],
    BaseModelAdmin,
)

