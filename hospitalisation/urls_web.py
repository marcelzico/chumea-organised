from django.urls import path

from . import views_web as v

app_name = 'hospitalisation_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Hospitalisation
    path('hospitalisations/', v.HospitalisationListView.as_view(), name='hospitalisation_liste'),
    path('hospitalisations/nouvelle/', v.HospitalisationCreateView.as_view(), name='hospitalisation_create'),
    path('admissions/<uuid:admission_pk>/hospitalisation/nouvelle/',
         v.HospitalisationCreateView.as_view(), name='hospitalisation_create_from_admission'),
    path('hospitalisations/<uuid:pk>/', v.HospitalisationDetailView.as_view(), name='hospitalisation_detail'),
    path('hospitalisations/<uuid:pk>/editer/', v.HospitalisationUpdateView.as_view(), name='hospitalisation_update'),
    path('hospitalisations/<uuid:pk>/supprimer/', v.HospitalisationDeleteView.as_view(), name='hospitalisation_delete'),
    path('hospitalisations/<uuid:pk>/sortir/', v.hospitalisation_sortir, name='hospitalisation_sortir'),
    path('hospitalisations/importer/', v.hospitalisation_import, name='hospitalisation_import'),
    path('hospitalisations/exporter/', v.hospitalisation_export, name='hospitalisation_export'),

    # Sortie
    path('admissions/<uuid:admission_pk>/sortie/nouvelle/',
         v.SortieCreateView.as_view(), name='sortie_create'),
    path('hospitalisations/<uuid:hospitalisation_pk>/sortie/nouvelle/',
         v.SortieCreateView.as_view(), name='sortie_create_from_hosp'),
    path('sorties/<uuid:pk>/', v.SortieDetailView.as_view(), name='sortie_detail'),
    path('sorties/<uuid:pk>/editer/', v.SortieUpdateView.as_view(), name='sortie_update'),

    # Décès
    path('deces/', v.DecesListView.as_view(), name='deces_liste'),
    path('deces/nouveau/', v.DecesCreateView.as_view(), name='deces_create'),
    path('atu/<uuid:episode_pk>/deces/nouveau/',
         v.DecesCreateView.as_view(), name='deces_create_from_atu'),
    path('hospitalisations/<uuid:hospitalisation_pk>/deces/nouveau/',
         v.DecesCreateView.as_view(), name='deces_create_from_hosp'),
    path('deces/<uuid:pk>/', v.DecesDetailView.as_view(), name='deces_detail'),
    path('deces/<uuid:pk>/editer/', v.DecesUpdateView.as_view(), name='deces_update'),
    path('deces/<uuid:pk>/supprimer/', v.DecesDeleteView.as_view(), name='deces_delete'),
    path('deces/importer/', v.deces_import, name='deces_import'),
    path('deces/exporter/', v.deces_export, name='deces_export'),
    
    # Mouvement patient
    path('hospitalisations/<uuid:hospitalisation_pk>/mouvement/nouveau/',
         v.MouvementPatientCreateView.as_view(), name='mouvement_create'),
]

