# observations/views_web.py
"""
Vues web M08 — une vue à la fois, testée avant d'ajouter la suivante.

Conventions socle :
- url_retour = URL RÉSOLUE (via reverse).
- breadcrumb = liste de tuples (label, url résolue ou None).
- url_liste, url_create, url_update, url_detail = NOMS d'URL.
- `object` / `patient` = le Patient (cohérent avec patient_detail).
"""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from patients.models import Patient
from admission.models import Admission
from hospitalisation.models import Hospitalisation

from .forms import (
    build_instance_forms, 
)
from .models import (
    ObservationInstance, ObservationTemplate,
    ObservationTempsInstance,
)
from .services import materialiser_observation

# ============================================================
#  Liste agrégée : observations + évolutions d'un patient
# ============================================================

def patient_observations(request, patient_pk):
    """Liste agrégée des observations initiales et évolutions d'un patient."""
    patient = get_object_or_404(Patient, pk=patient_pk)

    observations = (
        ObservationInstance.objects
        .filter(patient=patient)
        .select_related("template", "admission")
        .order_by("-date_heure")
    )

    ctx = {
        "patient": patient,
        "object": patient,
        "observations": observations,
        "titre_page": f"Observations — {patient}",
        "url_retour": reverse("patients_web:patient_detail", args=[patient.pk]),
        "url_liste": "observations_web:patient_observations",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations & évolutions", None),
        ],
    }
    return render(request, "observations/patient_observations.html", ctx)


# ============================================================
#  Détail d'une observation initiale
# ============================================================

def observation_detail(request, pk):
    """Détail d'une observation initiale (lecture seule)."""
    instance = get_object_or_404(
        ObservationInstance.objects
        .select_related("patient", "template", "admission", "cree_par")
        .prefetch_related(
            "appareils__appareil_template",
            "appareils__temps__temps_template",
            "appareils__temps__signes_cocher__signe_template",
            "appareils__temps__signes_completer__signe_template",
        ),
        pk=pk,
    )
    patient = instance.patient

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "titre_page": f"Observation initiale — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:patient_observations", args=[patient.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "url_update": "observations_web:observation_saisie",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Observation initiale", None),
        ],
    }
    return render(request, "observations/observation_detail.html", ctx)


# ============================================================
#  Saisie d'une observation initiale (GET + POST)
# ============================================================

def observation_saisie(request, pk):
    """
    Saisie des temps/signes d'une observation initiale.
    POST-Redirect-GET vers observation_detail après sauvegarde.
    """
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient", "template"),
        pk=pk,
    )
    patient = instance.patient

    data = request.POST if request.method == "POST" else None
    temps_forms = build_instance_forms(
        instance, ObservationTempsInstance, data=data,
    )

    if request.method == "POST":
        all_valid = all(
            tf["observations_form"].is_valid()
            and all(f.is_valid() for _, f in tf["cocher_forms"])
            and all(f.is_valid() for _, f in tf["completer_forms"])
            for tf in temps_forms
        )

        if all_valid:
            for tf in temps_forms:
                temps = tf["temps"]

                # Texte libre du temps
                temps.observations = tf["observations_form"].cleaned_data.get(
                    "observations", "",
                )
                temps.save()

                # Signes à cocher
                for sc, f in tf["cocher_forms"]:
                    sc.present = f.cleaned_data.get("present") or "non_evalue"
                    sc.cree_par = request.user
                    sc.save()

                # Signes à compléter
                for scom, f in tf["completer_forms"]:
                    type_valeur = scom.signe_template.type_valeur
                    field_name = {
                        "texte": "valeur_texte",
                        "nombre": "valeur_nombre",
                        "echelle": "valeur_nombre",
                        "choix": "valeur_choix",
                    }[type_valeur]
                    setattr(scom, field_name, f.cleaned_data.get(field_name))
                    scom.unite = scom.signe_template.unite or ""
                    scom.cree_par = request.user
                    scom.save()

            messages.success(request, "Observation enregistrée.")
            return redirect("observations_web:observation_detail", pk=instance.pk)

        messages.error(
            request,
            "Certaines valeurs sont invalides. Corrige les champs en rouge.",
        )

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "temps_forms": temps_forms,
        "titre_page": f"Saisie — {instance.template.nom}",
        "url_retour": reverse(
            "observations_web:observation_detail", args=[instance.pk],
        ),
        "url_liste": "observations_web:patient_observations",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observations", reverse(
                "observations_web:patient_observations", args=[patient.pk],
            )),
            ("Observation initiale", reverse(
                "observations_web:observation_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
    }
    return render(request, "observations/observation_saisie.html", ctx)


# ============================================================
#  Création d'une observation initiale (depuis une admission)
# ============================================================

def observation_create(request, admission_pk):
    """
    Crée l'ObservationInstance rattachée à une Admission (M10).
    - GET  : sélecteur de template (ObservationTemplate actifs du service).
    - POST : crée l'instance, matérialise, redirige vers la saisie.
    """
    admission = get_object_or_404(
        Admission.objects.select_related("patient", "service"),
        pk=admission_pk,
    )
    patient = admission.patient

    # Un seul template par défaut possible (contrainte clean() sur le form).
    templates = ObservationTemplate.objects.filter(
        service=admission.service, est_actif=True,
    ).order_by("-est_par_defaut", "nom")

    if request.method == "POST":
        template_id = request.POST.get("template")
        if not template_id:
            messages.error(request, "Choisis un template.")
        else:
            template = get_object_or_404(
                ObservationTemplate, pk=template_id, service=admission.service,
            )
            instance = ObservationInstance.objects.create(
                patient=patient,
                template=template,
                admission=admission,
                cree_par=request.user,
            )
            materialiser_observation(instance)
            messages.success(request, "Observation initiale créée.")
            return redirect("observations_web:observation_saisie", pk=instance.pk)

    # Pré-sélection : le template par défaut s'il existe, sinon le premier.
    default_tpl = templates.filter(est_par_defaut=True).first() or templates.first()

    ctx = {
        "admission": admission,
        "patient": patient,
        "object": patient,
        "templates": templates,
        "default_tpl_id": default_tpl.pk if default_tpl else None,
        "titre_page": f"Créer l'observation — {admission.numero_admission}",
        "url_retour": reverse(
            "parcours_patient_web:admission_detail",
            args=[patient.pk, admission.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Admission", reverse(
                "parcours_patient_web:admission_detail",
                args=[patient.pk, admission.pk],
            )),
            ("Créer l'observation", None),
        ],
    }
    return render(request, "observations/observation_create.html", ctx)


# ============================================================
#  Suppression d'une observation initiale
# ============================================================

def observation_delete(request, pk):
    """
    Confirmation puis suppression d'une ObservationInstance.
    Redirige vers l'admission (M10) après suppression.
    """
    instance = get_object_or_404(
        ObservationInstance.objects.select_related("patient", "admission", "template"),
        pk=pk,
    )
    patient = instance.patient
    admission = instance.admission

    if request.method == "POST":
        instance.delete()
        messages.success(request, "Observation initiale supprimée.")
        if admission:
            return redirect(
                "parcours_patient_web:admission_detail",
                patient_pk=patient.pk, pk=admission.pk,
            )
        return redirect("observations_web:patient_observations", patient_pk=patient.pk)

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "titre_page": "Supprimer l'observation initiale",
        "url_retour": reverse(
            "observations_web:observation_detail", args=[instance.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Observation initiale", reverse(
                "observations_web:observation_detail", args=[instance.pk],
            )),
            ("Supprimer", None),
        ],
    }
    return render(request, "observations/observation_delete_confirm.html", ctx)

