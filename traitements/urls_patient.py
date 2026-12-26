"""
URLs web M11 — actes (contexte patient).
Namespace : actes_patient_web
Préfixe : /patients/<patient_pk>/actes/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'traitements_patient_web'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/actes/', v.patient_traitements, name='patient_actes'),

    # Prescription Traitement
    path('<uuid:patient_pk>/actes/pt/nouveau/', v.PTCreateViewPatient.as_view(), name='pt_create'),
    path('<uuid:patient_pk>/actes/pt/<uuid:pk>/', v.PTDetailViewPatient.as_view(), name='pt_detail'),
    path('<uuid:patient_pk>/actes/pt/<uuid:pk>/editer/', v.PTUpdateViewPatient.as_view(), name='pt_update'),
    path('<uuid:patient_pk>/actes/pt/<uuid:pk>/supprimer/', v.PTDeleteViewPatient.as_view(), name='pt_delete'),

    # Suivi de traitement
    path('<uuid:patient_pk>/actes/suivi/<uuid:pk>/editer/',
        v.SuiviTraitementUpdateViewPatient.as_view(), name='suivi_update'),
]

