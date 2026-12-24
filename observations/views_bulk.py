"""
Vues bulk M08 — import/export de templates (JSON et CSV).

Réutilise les fonctions de `bulk.py`.
"""
import csv
import json

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from patients.models import Patient
from etablissements.models import Service

from .bulk import (
    export_template_csv,
    export_template_json,
    import_template_csv,
    import_template_json,
)
from .models import ObservationTemplate


# ---------- EXPORT ----------

def export_observation_template_json(request, pk):
    template = get_object_or_404(ObservationTemplate, pk=pk)
    data = export_template_json(template, "observation")
    response = HttpResponse(
        json.dumps(data, indent=2, ensure_ascii=False),
        content_type="application/json",
    )
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.json"'
    return response


def export_observation_template_csv(request, pk):
    template = get_object_or_404(ObservationTemplate, pk=pk)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{template.nom}.csv"'
    writer = csv.writer(response)
    export_template_csv(template, "observation", writer)
    return response


# ---------- IMPORT ----------

def create_template_json_inline(request):
    """Création d'un template en collant du JSON dans un textarea."""
    if request.method == "POST":
        try:
            data = json.loads(request.POST["json"])
            service_id = request.POST.get("service")
            patient_id = request.POST.get("patient")
            service = Service.objects.get(pk=service_id) if service_id else None
            patient = Patient.objects.get(pk=patient_id) if patient_id else None
            template = import_template_json(data, service=service, patient=patient)
            messages.success(request, f"Template « {template.nom} » créé.")
            return redirect("observations_bulk:create_template_json")
        except json.JSONDecodeError as e:
            messages.error(request, f"JSON invalide : {e}")
        except Exception as e:
            messages.error(request, f"Erreur : {e}")

    return render(request, "observations/create_template_json.html", {
        "services": Service.objects.all().order_by("nom"),
        "patients": Patient.objects.all().order_by("nom", "prenom"),
        "titre_page": "Créer un template depuis JSON",
        "url_retour": reverse("patients_web:patient_liste"),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Créer depuis JSON", None),
        ],
    })
    
