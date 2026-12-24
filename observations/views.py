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
from .models import (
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
# FLUX 1 — ADMISSION → OBSERVATION INITIALE
# ============================================================

def admission_create(request, patient_pk):
    """
    Crée une admission (via M10) et, si hospitalisation, matérialise
    une ObservationInstance depuis le template par défaut du service.
    """
    patient = get_object_or_404(Patient, pk=patient_pk)
    services = Service.objects.all()
    Admission, Hospitalisation = _get_parcours_models()

    if request.method == "POST":
        service = get_object_or_404(Service, pk=request.POST["service"])

        # Champs garantis par le contrat M08 → M10 (patient, service, motif).
        kwargs = {
            "patient": patient,
            "service": service,
            "motif": request.POST.get("motif", ""),
        }
        # Champ de décision : nom configurable, inséré seulement s'il existe
        # dans le modèle M10 (détection défensive via _meta).
        decision = _extraire_decision(request)
        if decision and hasattr(Admission, CHAMP_DECISION_ADMISSION):
            kwargs[CHAMP_DECISION_ADMISSION] = decision

        admission = Admission.objects.create(**kwargs)

        if decision == DECISION_HOSPITALISATION:
            Hospitalisation.objects.create(admission=admission)

            template = (
                ObservationTemplate.objects
                .filter(service=service, est_actif=True)
                .order_by("-est_par_defaut", "-version")
                .first()
            )
            if not template:
                messages.error(
                    request,
                    "Aucun template d'observation pour ce service.",
                )
                return redirect("observations_web:patient_detail", pk=patient.pk)

            instance = ObservationInstance.objects.create(
                template=template,
                patient=patient,
                admission=admission,
                cree_par=request.user if request.user.is_authenticated else None,
            )
            # materialiser_instance(instance, template, observation_models())
            return redirect("observations_web:observation_saisie", pk=instance.pk)

        messages.info(request, "Retour à la maison enregistré.")
        return redirect("observations_web:patient_detail", pk=patient.pk)

    return render(request, "observations/admission_form.html", {
        "patient": patient,
        "services": services,
    })


def observation_saisie(request, pk):
    """Saisie d'une observation initiale (web) + endpoint PUT JSON."""
    instance = get_object_or_404(
        ObservationInstance.objects.select_related(
            "template", "patient", "admission",
        ),
        pk=pk,
    )

    if request.method == "POST":
        # Branche JSON (client externe)
        if request.content_type == "application/json":
            payload = json.loads(request.body or "{}")
            # sauvegarder_instance(
            #     instance,
            #     {k: v for k, v in payload.items()},
            #     user=request.user,
            # )
            return JsonResponse({"ok": True, "id": str(instance.pk)})

        # Branche form (web)
        # sauvegarder_instance(instance, request.POST, user=request.user)
        messages.success(request, "Observation initiale enregistrée.")
        return redirect("observations_web:observation_detail", pk=instance.pk)

    if request.headers.get("Accept") == "application/json":
        return JsonResponse(_serialiser_instance_observation(instance))

    forms_data = build_instance_forms(instance, ObservationTempsInstance)
    return render(request, "observations/observation_form.html", {
        "instance": instance,
        "patient": instance.patient,
        "forms_data": forms_data,
        "titre": "Observation initiale",
    })


def observation_detail(request, pk):
    """Détail d'une observation initiale (web) ou JSON."""
    instance = get_object_or_404(
        ObservationInstance.objects.select_related(
            "template", "patient", "admission",
        ),
        pk=pk,
    )
    if request.headers.get("Accept") == "application/json":
        return JsonResponse(_serialiser_instance_observation(instance))
    return render(request, "observations/observation_detail.html", {
        "instance": instance,
        "titre": "Observation initiale",
    })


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
                reverse("admin:observations_observationtemplate_change", args=[template.pk]),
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
                reverse("admin:observations_observationtemplate_change", args=[template.pk]),
            )

    gabarits = GabaritTemplate.objects.filter(est_actif=True)
    return render(request, "observations/choisir_gabarit.html", {
        "cible": "observation",
        "service": service,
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


