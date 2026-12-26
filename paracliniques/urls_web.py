"""
URLs web M11 — actes (contexte global).
Namespace : actes_web
"""
from django.urls import path

from . import views_web as v

app_name = 'paracliniques_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Prescription Examen Consultation (PEC)
    path('pec/', v.PrescriptionExamenConsultationListView.as_view(), name='pec_liste'),
    path('pec/nouveau/', v.PrescriptionExamenConsultationCreateView.as_view(), name='pec_create'),
    path('visites/<uuid:visite_pk>/pec/nouveau/',
         v.PrescriptionExamenConsultationCreateView.as_view(), name='pec_create_from_visite'),
    path('pec/<uuid:pk>/', v.PrescriptionExamenConsultationDetailView.as_view(), name='pec_detail'),
    path('pec/<uuid:pk>/editer/', v.PrescriptionExamenConsultationUpdateView.as_view(), name='pec_update'),
    path('pec/<uuid:pk>/supprimer/', v.PrescriptionExamenConsultationDeleteView.as_view(), name='pec_delete'),
    path('pec/importer/', v.pec_import, name='pec_import'),
    path('pec/exporter/', v.pec_export, name='pec_export'),

    # Prescription Examen Admission (PEA)
    path('pea/', v.PrescriptionExamenAdmissionListView.as_view(), name='pea_liste'),
    path('pea/nouveau/', v.PrescriptionExamenAdmissionCreateView.as_view(), name='pea_create'),
    path('admissions/<uuid:admission_pk>/pea/nouveau/',
         v.PrescriptionExamenAdmissionCreateView.as_view(), name='pea_create_from_admission'),
    path('pea/<uuid:pk>/', v.PrescriptionExamenAdmissionDetailView.as_view(), name='pea_detail'),
    path('pea/<uuid:pk>/editer/', v.PrescriptionExamenAdmissionUpdateView.as_view(), name='pea_update'),
    path('pea/<uuid:pk>/supprimer/', v.PrescriptionExamenAdmissionDeleteView.as_view(), name='pea_delete'),
    path('pea/importer/', v.pea_import, name='pea_import'),
    path('pea/exporter/', v.pea_export, name='pea_export'),

    # Résultats
    path('resultats-consultation/<uuid:pk>/editer/',
         v.ExamenItemResultatConsultationUpdateView.as_view(),
         name='resultat_consultation_update'),
    path('resultats-admission/<uuid:pk>/editer/',
         v.ExamenItemResultatAdmissionUpdateView.as_view(),
         name='resultat_admission_update'),
]

