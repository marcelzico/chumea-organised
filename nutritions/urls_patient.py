from django.urls import path
from . import views_patient as v

app_name = 'nutritions_patient'

urlpatterns = [
    # Récap nutrition d'un patient (HTML ou JSON via ?format=json)
    path('<uuid:patient_pk>/', v.PatientNutritionDetailView.as_view(), name='detail'),

    # Allaitement
    path('<uuid:patient_pk>/allaitement/nouveau/', v.PatientAllaitementCreateView.as_view(), name='allaitement_create'),
    path('<uuid:patient_pk>/allaitement/<uuid:pk>/modifier/', v.PatientAllaitementUpdateView.as_view(), name='allaitement_update'),
    path('<uuid:patient_pk>/allaitement/<uuid:pk>/supprimer/', v.PatientAllaitementDeleteView.as_view(), name='allaitement_delete'),

    # Alimentation
    path('<uuid:patient_pk>/alimentation/nouveau/', v.PatientAlimentationCreateView.as_view(), name='alimentation_create'),
    path('<uuid:patient_pk>/alimentation/<uuid:pk>/supprimer/', v.PatientAlimentationDeleteView.as_view(), name='alimentation_delete'),
]