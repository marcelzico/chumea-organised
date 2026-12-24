from django.urls import path

from . import views as v

app_name = "observations"


urlpatterns = [
    # Flux 1 — admission → observation initiale
    path(
        "patients/<uuid:patient_pk>/admission/",
        v.admission_create, name="admission_create",
    ),
    path(
        "observations/<uuid:pk>/saisie/",
        v.observation_saisie, name="observation_saisie",
    ),
    path(
        "observations/<uuid:pk>/",
        v.observation_detail, name="observation_detail",
    ),

    # Gabarits
    path(
        "gabarits/observation/service/<uuid:service_pk>/",
        v.choisir_gabarit_observation, name="choisir_gabarit_observation",
    ),
]

