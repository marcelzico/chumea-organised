"""
Admin M10 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import (
    Admission, EpisodeATU, 
)



# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(EpisodeATU)
class EpisodeATUAdmin(BaseModelAdmin):
    list_display = (
        'date_heure_arrivee', 'triage', 'statut_episode',
        'mode_arrivee', 'patient_anonyme', 'date_heure_cloture',
    )
    list_filter = ('statut_episode', 'triage', 'mode_arrivee', 'patient_anonyme')
    search_fields = (
        'visite__patient__numero_patient', 'visite__patient__nom',
        'raison', 'action',
    )
    readonly_fields = ('date_heure_cloture',)
    date_hierarchy = 'date_heure_arrivee'
    autocomplete_fields = ('visite', 'cree_par')


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Admission)
class AdmissionAdmin(BaseModelAdmin):
    list_display = (
        'numero_admission', 'patient', 'visite', 'type_admission', 'statut',
        'service', 'date_heure_admission', 'date_heure_validation',
    )
    list_filter = ('statut', 'type_admission', 'service')
    search_fields = (
        'numero_admission', 'patient__numero_patient',
        'patient__nom', 'patient__prenom',
    )
    readonly_fields = ('date_heure_validation', 'numero_admission')
    date_hierarchy = 'date_heure_admission'
    # autocomplete_fields = ('patient', 'episode_atu', 'service', 'unite')
    fieldsets = (
        ("Identification", {
            'fields': ('numero_admission', 'patient', 'episode_atu',
                       'type_admission', 'statut'),
        }),
        ("Orientation médicale", {
            'fields': ('service', 'unite', 'motif_admission'),
        }),
        ("Dates", {
            'fields': ('date_heure_admission', 'date_heure_validation'),
        }),
        ("Validation", {
            'fields': ('id_utilisateur_enregistreur', 'id_utilisateur_validateur',
                       'id_medecin_demandeur'),
        }),
    )

