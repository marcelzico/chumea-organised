"""
Admin M11 — actes (version remaniée).
"""
from django.contrib import admin

from core.admin import BaseModelAdmin

from .models import (
    PrescriptionTraitement, Protocole, ProtocoleItem,
    SuiviTraitement, TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — INLINES                                      ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstanceInline(admin.TabularInline):
    model = TraitementItemInstance
    extra = 0
    fields = ('nom', 'type', 'dosage', 'frequence_code', 'duree', 'symptomatique', 'etiologique')
    show_change_link = True


class ProtocoleItemInline(admin.TabularInline):
    model = ProtocoleItem
    extra = 0
    fields = ('template', 'ordre', 'ajustable')


class SuiviTraitementInline(admin.TabularInline):
    model = SuiviTraitement
    extra = 0
    fields = ('date_heure_prevue', 'type_suivi', 'pris', 'date_heure_effective',
              'id_professionnel')


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — PRESCRIPTIONS                                ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(PrescriptionTraitement)
class PrescriptionTraitementAdmin(BaseModelAdmin):
    list_display = ('patient', 'version', 'type_ajustement', 'date_heure',
                    'id_prescripteur')
    list_filter = ('type_ajustement',)
    search_fields = ('patient__numero_patient', 'patient__nom')
    date_hierarchy = 'date_heure'
    # autocomplete_fields = ('patient', 'id_prescripteur', 'visite',
                        #    'episode_atu', 'admission', 'hospitalisation',
                        #    'protocole_source')
    inlines = [TraitementItemInstanceInline]


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — TEMPLATES                                    ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(TraitementItemTemplate)
class TraitementItemTemplateAdmin(BaseModelAdmin):
    list_display = ('nom', 'type', 'categorie', 'version', 'est_actif', 'est_par_defaut')
    list_filter = ('type', 'categorie', 'est_actif')
    search_fields = ('nom', 'dosage')


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — PROTOCOLES                                   ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(Protocole)
class ProtocoleAdmin(BaseModelAdmin):
    list_display = ('nom', 'categorie', 'est_actif')
    list_filter = ('categorie', 'est_actif')
    search_fields = ('nom', 'description')
    inlines = [ProtocoleItemInline]


@admin.register(ProtocoleItem)
class ProtocoleItemAdmin(BaseModelAdmin):
    list_display = ('protocole', 'template', 'ordre', 'ajustable')
    # autocomplete_fields = ('protocole', 'template')


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — INSTANCES                                    ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(TraitementItemInstance)
class TraitementItemInstanceAdmin(BaseModelAdmin):
    list_display = ('nom', 'prescription', 'type', 'dosage', 'frequence_code',
                    'duree', 'symptomatique', 'etiologique')
    list_filter = ('type', 'symptomatique', 'etiologique')
    search_fields = ('nom',)
    # autocomplete_fields = ('prescription', 'template_source')
    inlines = [SuiviTraitementInline]


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT — SUIVI                                        ║
# ╚════════════════════════════════════════════════════════════╝

@admin.register(SuiviTraitement)
class SuiviTraitementAdmin(BaseModelAdmin):
    list_display = ('item_instance', 'type_suivi', 'date_heure_prevue',
                    'pris', 'date_heure_effective')
    list_filter = ('type_suivi', 'pris')
    date_hierarchy = 'date_heure_prevue'
    # autocomplete_fields = ('item_instance', 'id_professionnel')


