"""
URLs web M08 — observations & évolutions.

Conventions :
- Module intégré au patient : les routes sont préfixées par le patient_pk
  quand elles concernent la liste, sinon par l'instance.
- `app_name = "observations_web"` → reverse("observations_web:xxx").
- Pas de route de création d'Admission/Hospitalisation ici : c'est M10
  (parcours) qui les gère. M08 ne fait que s'y rattacher.
"""
from django.urls import path

from . import views_web as v

app_name = "evolutions_web"

urlpatterns = [
    # # Évolution
    path(
        "evolutions/<uuid:pk>/",
        v.evolution_detail,
        name="evolution_detail",
    ),
    path(
        "evolutions/<uuid:pk>/saisie/",
        v.evolution_saisie,
        name="evolution_saisie",
    ),
    path(
        "evolutions/template/<uuid:pk>/editer/",
        v.evolution_template_edit,
        name="evolution_template_edit",
    ),
]


urlpatterns += [
    # Création / suppression évolution
    path(
        "hospitalisations/<uuid:hospitalisation_pk>/evolution/creer/",
        v.evolution_create, name="evolution_create",
    ),
    path(
        "evolutions/<uuid:pk>/supprimer/",
        v.evolution_delete, name="evolution_delete",
    ),

    # Édition template évolution (3 niveaux)
    path(
        "evolutions/template/<uuid:pk>/editer/",
        v.evolution_template_edit, name="evolution_template_edit",
    ),
    path(
        "evolutions/appareil/<uuid:pk>/editer/",
        v.evolution_appareil_edit, name="evolution_appareil_edit",
    ),
    path(
        "evolutions/temps/<uuid:pk>/editer/",
        v.evolution_temps_edit, name="evolution_temps_edit",
    ),
]


