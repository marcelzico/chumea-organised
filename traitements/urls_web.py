"""
URLs web M11 — actes (contexte global).
Namespace : actes_web
"""
from django.urls import path

from . import views_web as v

app_name = 'traitements_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Prescription Traitement (PT)
    path('pt/', v.PrescriptionTraitementListView.as_view(), name='pt_liste'),
    path('pt/nouveau/', v.PrescriptionTraitementCreateView.as_view(), name='pt_create'),
    path('pt/<uuid:pk>/', v.PrescriptionTraitementDetailView.as_view(), name='pt_detail'),
    path('pt/<uuid:pk>/editer/', v.PrescriptionTraitementUpdateView.as_view(), name='pt_update'),
    path('pt/<uuid:pk>/supprimer/', v.PrescriptionTraitementDeleteView.as_view(), name='pt_delete'),

    # Traitement Templates (bibliothèque)
    path('templates/', v.TraitementItemTemplateListView.as_view(), name='tt_liste'),
    path('templates/nouveau/', v.TraitementItemTemplateCreateView.as_view(), name='tt_create'),
    path('templates/<uuid:pk>/', v.TraitementItemTemplateDetailView.as_view(), name='tt_detail'),
    path('templates/<uuid:pk>/editer/', v.TraitementItemTemplateUpdateView.as_view(), name='tt_update'),
    path('templates/<uuid:pk>/supprimer/', v.TraitementItemTemplateDeleteView.as_view(), name='tt_delete'),
    path('templates/importer/', v.tt_import, name='tt_import'),
    path('templates/exporter/', v.tt_export, name='tt_export'),

    # Protocoles
    path('protocoles/', v.ProtocoleListView.as_view(), name='protocole_liste'),
    path('protocoles/nouveau/', v.ProtocoleCreateView.as_view(), name='protocole_create'),
    path('protocoles/<uuid:pk>/', v.ProtocoleDetailView.as_view(), name='protocole_detail'),
    path('protocoles/<uuid:pk>/editer/', v.ProtocoleUpdateView.as_view(), name='protocole_update'),
    path('protocoles/<uuid:pk>/supprimer/', v.ProtocoleDeleteView.as_view(), name='protocole_delete'),
    path('protocoles/importer/', v.protocole_import, name='protocole_import'),
    path('protocoles/exporter/', v.protocole_export, name='protocole_export'),

    # Suivi de traitement
    path('suivi/', v.SuiviTraitementListView.as_view(), name='suivi_liste'),
    path('suivi/nouveau/', v.SuiviTraitementCreateView.as_view(), name='suivi_create'),
    path('suivi/<uuid:pk>/editer/', v.SuiviTraitementUpdateView.as_view(), name='suivi_update'),
]

