from django.urls import path

from . import views as v

app_name = "evolutions"


urlpatterns = [
    # Flux 2 — évolution
    path(
        "evolutions/template/<uuid:pk>/editer/",
        v.evolution_template_edit, name="evolution_template_edit",
    ),
    path(
        "evolutions/hospitalisation/<uuid:hospitalisation_pk>/nouvelle/",
        v.evolution_instance_create, name="evolution_instance_create",
    ),
    path(
        "evolutions/<uuid:pk>/saisie/",
        v.evolution_saisie, name="evolution_saisie",
    ),
    path(
        "evolutions/<uuid:pk>/",
        v.evolution_detail, name="evolution_detail",
    ),
    path(
        "gabarits/evolution/hospitalisation/<uuid:hospitalisation_pk>/",
        v.choisir_gabarit_evolution, name="choisir_gabarit_evolution",
    ),
]

