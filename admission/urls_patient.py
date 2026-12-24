"""
URLs M10 — parcours (contexte patient).
Toutes les URLs sont scopées patient : /patients/<patient_pk>/parcours/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'admission_patient_web'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/parcours/', v.patient_parcours, name='patient_parcours'),

    # Épisode ATU
    path('<uuid:patient_pk>/parcours/atu/nouveau/', v.EpisodeATUCreateViewPatient.as_view(), name='atu_create'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/', v.EpisodeATUDetailViewPatient.as_view(), name='atu_detail'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/editer/', v.EpisodeATUUpdateViewPatient.as_view(), name='atu_update'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/clore/', v.atu_clore, name='atu_clore'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/audio/', v.atu_audio_upload, name='atu_audio_upload'),

    # Admission
    path('<uuid:patient_pk>/parcours/admission/nouvelle/', v.AdmissionCreateViewPatient.as_view(), name='admission_create'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:episode_pk>/admission/nouvelle/', v.AdmissionCreateViewPatient.as_view(), name='admission_create_from_atu'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/', v.AdmissionDetailViewPatient.as_view(), name='admission_detail'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/editer/', v.AdmissionUpdateViewPatient.as_view(), name='admission_update'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/valider/', v.admission_valider, name='admission_valider'),
]

