"""
URLs bulk M08 — import/export de templates et gabarits (JSON/CSV).

Séparé de urls_web.py pour garder le cœur (liste, détail, saisie) lisible.
À inclure dans urls.py racine sous le même préfixe que urls_web.
"""
from django.urls import path

from . import views_bulk as vb

app_name = "observations_bulk"

urlpatterns = [
    # Import
    path("templates/creer-json/", vb.create_template_json_inline, name="create_template_json"),

    # Exports
    path(
        "templates/observation/<uuid:pk>/export.json",
        vb.export_observation_template_json, name="export_observation_json",
    ),
    path(
        "templates/observation/<uuid:pk>/export.csv",
        vb.export_observation_template_csv, name="export_observation_csv",
    ),
]
