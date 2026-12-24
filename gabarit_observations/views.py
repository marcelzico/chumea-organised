"""
Vues API JSON du module M08.

Pas de templates : ce module expose des endpoints JSON consommés par
les vues web (`views_web.py`) ou par un éventuel client externe.

Dépend de M10 (parcours.Admission / parcours.Hospitalisation) via
imports lazy — M08 reste importable même si M10 n'est pas encore livré.
"""
import json

from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from patients.models import Patient
from etablissements.models import Service

from .bulk import (
    export_template_csv,
    export_template_json,
    import_template_csv,
    import_template_json,
)
from .constants import CHAMP_DECISION_ADMISSION, DECISION_HOSPITALISATION
from .forms import build_instance_forms
from evolutions.models import (
    EvolutionInstance,
    EvolutionTempsInstance,
)
from observations.models import (
    ObservationInstance,
    ObservationTempsInstance,
    ObservationTemplate,
)


# ============================================================
# Helpers M10 (import lazy)
# ============================================================

def _get_parcours_models():
    """Import lazy des modèles M10 — évite les imports circulaires."""
    try:
        from admission.models import Admission
        from hospitalisation.models import Hospitalisation
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Le module M10 (parcours) n'est pas installé. "
            "M08 en a besoin pour les admissions/hospitalisations."
        ) from exc
    return Admission, Hospitalisation


def _extraire_decision(request):
    """
    Lit la décision d'admission depuis le POST, en utilisant le nom de
    champ configuré dans constants.CHAMP_DECISION_ADMISSION.
    Fallback silencieux si le champ n'existe pas dans M10.
    """
    return request.POST.get(CHAMP_DECISION_ADMISSION, "")


# ============================================================
# SÉLECTION DE GABARIT
# ============================================================

def choisir_gabarit_observation(request, service_pk):
    """Étape intermédiaire : créer de zéro OU cloner un gabarit (observation)."""
    from .models import GabaritTemplate, ObservationTemplate
    from .services import clone_gabarit_to_observation

    service = get_object_or_404(Service, pk=service_pk)

    if request.method == "POST":
        mode = request.POST.get("mode")
        nom = request.POST.get("nom", "").strip()

        if mode == "zero":
            template = ObservationTemplate.objects.create(
                nom=nom or f"Template {service.nom}",
                description=request.POST.get("description", ""),
                service=service,
            )
            messages.success(request, "Template vide créé. Complétez-le.")
            return redirect(
                reverse("admin:gabarit_observations_observationtemplate_change", args=[template.pk]),
            )

        elif mode == "gabarit":
            gabarit_id = request.POST.get("gabarit")
            gabarit = get_object_or_404(GabaritTemplate, pk=gabarit_id)
            template = clone_gabarit_to_observation(
                gabarit, service, nom=nom or gabarit.nom,
            )
            messages.success(
                request,
                f"Template créé depuis le gabarit « {gabarit.nom} ».",
            )
            return redirect(
                reverse("admin:gabarit_observations_observationtemplate_change", args=[template.pk]),
            )

    gabarits = GabaritTemplate.objects.filter(est_actif=True)
    return render(request, "gabarit_observations_choisir_gabarit.html", {
        "cible": "observation",
        "service": service,
        "gabarits": gabarits,
    })


def choisir_gabarit_evolution(request, hospitalisation_pk):
    """Étape intermédiaire : créer de zéro OU cloner un gabarit (évolution)."""
    from .models import EvolutionTemplate, GabaritTemplate
    from .services import clone_gabarit_to_evolution
    _, Hospitalisation = _get_parcours_models()

    hosp = get_object_or_404(
        Hospitalisation.objects.select_related("admission__patient"),
        pk=hospitalisation_pk,
    )
    patient = hosp.admission.patient

    if request.method == "POST":
        mode = request.POST.get("mode")
        nom = request.POST.get("nom", "").strip()

        if mode == "zero":
            template = EvolutionTemplate.objects.create(
                nom=nom or f"Évolution {patient}",
                description=request.POST.get("description", ""),
                patient=patient,
                hospitalisation=hosp,
            )
            messages.success(request, "Template d'évolution vide créé.")
            return redirect(
                "gabarit_observations_web:evolution_template_edit", pk=template.pk,
            )

        elif mode == "gabarit":
            gabarit_id = request.POST.get("gabarit")
            gabarit = get_object_or_404(GabaritTemplate, pk=gabarit_id)
            template = clone_gabarit_to_evolution(
                gabarit, patient, hospitalisation=hosp,
                nom=nom or f"{gabarit.nom} — {patient}",
            )
            messages.success(
                request,
                f"Évolution créée depuis le gabarit « {gabarit.nom} ».",
            )
            return redirect(
                "gabarit_observationsweb:evolution_template_edit", pk=template.pk,
            )

    gabarits = GabaritTemplate.objects.filter(est_actif=True)
    return render(request, "gabarit_observations_choisir_gabarit.html", {
        "cible": "evolution",
        "patient": patient,
        "hospitalisation": hosp,
        "gabarits": gabarits,
    })


# ============================================================
# Sérialisation JSON minimale
# ============================================================

def _serialiser_instance_observation(instance):
    return {
        "id": str(instance.pk),
        "type": "observation",
        "patient": str(instance.patient_id),
        "template": str(instance.template_id),
        "admission": str(instance.admission_id),
        "date_heure": instance.date_heure.isoformat(),
        "statut": instance.statut,
        "conclusion": instance.conclusion,
        "appareils": [
            {
                "id": str(app.pk),
                "appareil": app.appareil_template.appareil,
                "ordre": app.ordre,
                "observations": app.observations,
                "temps": [
                    {
                        "id": str(t.pk),
                        "nom": t.temps_template.nom,
                        "ordre": t.ordre,
                        "observations": t.observations,
                        "signes_cocher": [
                            {"id": str(sc.pk), "nom": sc.signe_template.nom,
                             "present": sc.present}
                            for sc in t.signes_cocher.all()
                        ],
                        "signes_completer": [
                            {"id": str(scom.pk),
                             "nom": scom.signe_template.nom,
                             "valeur": scom.valeur_affichee}
                            for scom in t.signes_completer.all()
                        ],
                    }
                    for t in app.temps.all()
                ],
            }
            for app in instance.appareils.all()
        ],
    }


def _serialiser_instance_evolution(instance):
    data = _serialiser_instance_observation(instance) if False else {}
    return {
        "id": str(instance.pk),
        "type": "evolution",
        "patient": str(instance.patient_id),
        "template": str(instance.template_id),
        "hospitalisation": str(instance.hospitalisation_id),
        "date_heure": instance.date_heure.isoformat(),
        "statut": instance.statut,
        "conclusion": instance.conclusion,
        "appareils": [
            {
                "id": str(app.pk),
                "appareil": app.appareil_template.appareil,
                "ordre": app.ordre,
                "observations": app.observations,
                "temps": [
                    {
                        "id": str(t.pk),
                        "nom": t.temps_template.nom,
                        "ordre": t.ordre,
                        "observations": t.observations,
                        "signes_cocher": [
                            {"id": str(sc.pk), "nom": sc.signe_template.nom,
                             "present": sc.present}
                            for sc in t.signes_cocher.all()
                        ],
                        "signes_completer": [
                            {"id": str(scom.pk),
                             "nom": scom.signe_template.nom,
                             "valeur": scom.valeur_affichee}
                            for scom in t.signes_completer.all()
                        ],
                    }
                    for t in app.temps.all()
                ],
            }
            for app in instance.appareils.all()
        ],
    }


