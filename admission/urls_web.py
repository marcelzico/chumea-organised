from django.urls import path

from . import views_web as v

app_name = 'admission_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Épisode ATU
    path('atu/', v.EpisodeATUListView.as_view(), name='atu_liste'),
    path('atu/nouveau/', v.EpisodeATUCreateView.as_view(), name='atu_create'),
    path('atu/<uuid:pk>/', v.EpisodeATUDetailView.as_view(), name='atu_detail'),
    path('atu/<uuid:pk>/editer/', v.EpisodeATUUpdateView.as_view(), name='atu_update'),
    path('atu/<uuid:pk>/supprimer/', v.EpisodeATUDeleteView.as_view(), name='atu_delete'),
    path('atu/<uuid:pk>/clore/', v.atu_clore, name='atu_clore'),
    path('atu/<uuid:pk>/audio/', v.atu_audio_upload, name='atu_audio_upload'),
    path('atu/importer/', v.atu_import, name='atu_import'),
    path('atu/exporter/', v.atu_export, name='atu_export'),

    # Admission
    path('admissions/', v.AdmissionListView.as_view(), name='admission_liste'),
    path('admissions/nouvelle/', v.AdmissionCreateView.as_view(), name='admission_create'),
    path('atu/<uuid:episode_pk>/admission/nouvelle/',
         v.AdmissionCreateView.as_view(), name='admission_create_from_atu'),
    path('admissions/<uuid:pk>/', v.AdmissionDetailView.as_view(), name='admission_detail'),
    path('admissions/<uuid:pk>/editer/', v.AdmissionUpdateView.as_view(), name='admission_update'),
    path('admissions/<uuid:pk>/supprimer/', v.AdmissionDeleteView.as_view(), name='admission_delete'),
    path('admissions/<uuid:pk>/valider/', v.admission_valider, name='admission_valider'),
    path('admissions/importer/', v.admission_import, name='admission_import'),
    path('admissions/exporter/', v.admission_export, name='admission_export'),
]

