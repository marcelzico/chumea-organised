"""
URLs bulk M08 — import/export de templates et gabarits (JSON/CSV).

Séparé de urls_web.py pour garder le cœur (liste, détail, saisie) lisible.
À inclure dans urls.py racine sous le même préfixe que urls_web.
"""
from django.urls import path

from . import views_bulk as vb

app_name = "evolutions_bulk"

urlpatterns = [
    # Import
    path("templates/importer/", vb.import_template_view, name="import_template"),
    path("templates/creer-json/", vb.create_template_json_inline, name="create_template_json"),

    # Exports
    path(
        "templates/evolution/<uuid:pk>/export.json",
        vb.export_evolution_template_json, name="export_evolution_json",
    ),
    path(
        "templates/evolution/<uuid:pk>/export.csv",
        vb.export_evolution_template_csv, name="export_evolution_csv",
    ),
    path(
        "templates/gabarit/<uuid:pk>/export.json",
        vb.export_gabarit_json_view, name="export_gabarit_json",
    ),
]
