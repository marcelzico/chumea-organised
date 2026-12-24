from django.urls import path

from . import views as v

app_name = "gabarit_observations"


urlpatterns = [
    # Gabarits
    path(
        "gabarits/observation/service/<uuid:service_pk>/",
        v.choisir_gabarit_observation, name="choisir_gabarit_observation",
    ),
    path(
        "gabarits/evolution/hospitalisation/<uuid:hospitalisation_pk>/",
        v.choisir_gabarit_evolution, name="choisir_gabarit_evolution",
    ),
]

