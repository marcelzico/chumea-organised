"""
Admin M10 — hérite de core.admin.BaseModelAdmin (soft delete, all_objects).
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie
)


# ╔════════════════════════════════════════════════════════════╗
# ║  INLINES                                                   ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientInline(admin.TabularInline):
    model = MouvementPatient
    extra = 0
    fields = ('type_mouvement', 'date_heure', 'ancien_lit', 'nouveau_lit', 'motif')


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Hospitalisation)
class HospitalisationAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'admission', 'service', 'lit',
        'date_heure_entree', 'date_heure_sortie',
    )
    list_filter = ('service',)
    search_fields = (
        'patient__numero_patient', 'patient__nom',
        'admission__numero_admission',
    )
    readonly_fields = ('date_heure_sortie',)
    date_hierarchy = 'date_heure_entree'
    # autocomplete_fields = ('patient', 'admission', 'service', 'unite', 'lit')
    inlines = [MouvementPatientInline]


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(MouvementPatient)
class MouvementPatientAdmin(BaseModelAdmin):
    list_display = ('type_mouvement', 'hospitalisation', 'date_heure',
                    'ancien_lit', 'nouveau_lit')
    list_filter = ('type_mouvement',)
    # autocomplete_fields = ('hospitalisation', 'ancien_lit', 'nouveau_lit')


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Sortie)
class SortieAdmin(BaseModelAdmin):
    list_display = ('patient', 'type_sortie', 'date_heure',
                    'hospitalisation', 'admission')
    list_filter = ('type_sortie',)
    search_fields = ('patient__numero_patient', 'patient__nom')
    # autocomplete_fields = ('patient', 'hospitalisation', 'admission')


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Deces)
class DecesAdmin(BaseModelAdmin):
    list_display = ('patient', 'date_heure_deces', 'cause_directe',
                    'type_cause', 'certificat_etabli')
    list_filter = ('type_cause', 'certificat_etabli', 'autopsie_demandee')
    search_fields = ('patient__numero_patient', 'patient__nom', 'cause_directe')
    date_hierarchy = 'date_heure_deces'
    # autocomplete_fields = ('patient', 'episode_atu', 'hospitalisation',
    #                        'id_medecin_constat', 'id_medecin_certificateur')
    
