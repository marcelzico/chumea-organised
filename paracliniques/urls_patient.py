"""
URLs web M11 — actes (contexte patient).
Namespace : actes_patient_web
Préfixe : /patients/<patient_pk>/actes/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'paracliniques_web'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/actes/', v.patient_paracliniques, name='patient_actes'),

    # Prescription Examen Consultation
    path('<uuid:patient_pk>/actes/pec/nouveau/', v.PECCreateViewPatient.as_view(), name='pec_create'),
    path('<uuid:patient_pk>/actes/visite/<uuid:visite_pk>/pec/nouveau/',
         v.PECCreateViewPatient.as_view(), name='pec_create_from_visite'),
    path('<uuid:patient_pk>/actes/pec/<uuid:pk>/', v.PECDetailViewPatient.as_view(), name='pec_detail'),
    path('<uuid:patient_pk>/actes/pec/<uuid:pk>/editer/', v.PECUpdateViewPatient.as_view(), name='pec_update'),
    path('<uuid:patient_pk>/actes/pec/<uuid:pk>/supprimer/', v.PECDeleteViewPatient.as_view(), name='pec_delete'),

    # Prescription Examen Admission
    path('<uuid:patient_pk>/actes/pea/nouveau/', v.PEACreateViewPatient.as_view(), name='pea_create'),
    path('<uuid:patient_pk>/actes/admission/<uuid:admission_pk>/pea/nouveau/',
         v.PEACreateViewPatient.as_view(), name='pea_create_from_admission'),
    path('<uuid:patient_pk>/actes/pea/<uuid:pk>/', v.PEADetailViewPatient.as_view(), name='pea_detail'),
    path('<uuid:patient_pk>/actes/pea/<uuid:pk>/editer/', v.PEAUpdateViewPatient.as_view(), name='pea_update'),
    path('<uuid:patient_pk>/actes/pea/<uuid:pk>/supprimer/', v.PEADeleteViewPatient.as_view(), name='pea_delete'),

    # Résultats
    path('<uuid:patient_pk>/actes/resultat-consultation/<uuid:pk>/editer/',
         v.ResultatConsultationUpdateViewPatient.as_view(), name='resultat_consultation_update'),
    path('<uuid:patient_pk>/actes/resultat-admission/<uuid:pk>/editer/',
         v.ResultatAdmissionUpdateViewPatient.as_view(), name='resultat_admission_update'),

]

