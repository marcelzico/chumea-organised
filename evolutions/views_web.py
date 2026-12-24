# evolutions/views_web.py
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
    EvolutionTemplateForm,
    EvolutionAppareilFormSet,
    EvolutionAppareilTemplate,
    EvolutionAppareilTemplateForm,
    EvolutionTempsTemplate,
    EvolutionTempsFormSet,
    EvolutionTempsTemplateForm,
    EvolutionSigneCocherFormSet,
    EvolutionSigneCompleterFormSet
)
from .models import (
    EvolutionInstance, EvolutionTemplate,
    EvolutionTempsInstance,
)
from .services import materialiser_evolution


# ============================================================
#  Détail d'une évolution
# ============================================================

def evolution_detail(request, pk):
    """Détail d'une évolution (lecture seule)."""
    instance = get_object_or_404(
        EvolutionInstance.objects
        .select_related("patient", "template", "hospitalisation", "cree_par")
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
        "titre_page": f"Évolution — {instance.template.nom}",
        "url_retour": reverse(
            "evolutions_web:patient_evolutions", args=[patient.pk],
        ),
        "url_liste": "evolutions_web:patient_evolutions",
        "url_update": "evolutions_web:evolution_saisie",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("evolutions", reverse(
                "evolutions_web:patient_evolutions", args=[patient.pk],
            )),
            ("Évolution", None),
        ],
    }
    return render(request, "evolutions/evolution_detail.html", ctx)


# ============================================================
#  Saisie d'une évolution (GET + POST)
# ============================================================

def evolution_saisie(request, pk):
    """Saisie des temps/signes d'une évolution. POST-Redirect-GET."""
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient", "template"),
        pk=pk,
    )
    patient = instance.patient

    data = request.POST if request.method == "POST" else None
    temps_forms = build_instance_forms(
        instance, EvolutionTempsInstance, data=data,
    )

    if request.method == "POST":
        all_valid = all(
            tf["evolutions_form"].is_valid()
            and all(f.is_valid() for _, f in tf["cocher_forms"])
            and all(f.is_valid() for _, f in tf["completer_forms"])
            for tf in temps_forms
        )

        if all_valid:
            for tf in temps_forms:
                temps = tf["temps"]
                temps.evolutions = tf["evolutions_form"].cleaned_data.get(
                    "evolutions", "",
                )
                temps.save()

                for sc, f in tf["cocher_forms"]:
                    sc.present = f.cleaned_data.get("present") or "non_evalue"
                    sc.cree_par = request.user
                    sc.save()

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

            messages.success(request, "Évolution enregistrée.")
            return redirect("evolutions_web:evolution_detail", pk=instance.pk)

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
            "evolutions_web:evolution_detail", args=[instance.pk],
        ),
        "url_liste": "evolutions_web:patient_evolutions",
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("evolutions", reverse(
                "evolutions_web:patient_evolutions", args=[patient.pk],
            )),
            ("Évolution", reverse(
                "evolutions_web:evolution_detail", args=[instance.pk],
            )),
            ("Saisie", None),
        ],
    }
    return render(request, "evolutions/evolution_saisie.html", ctx)


# ============================================================
#  Édition du template d'évolution (structure)
# ============================================================

def evolution_template_edit(request, pk):
    """
    Édition de la structure d'un EvolutionTemplate (nom, description, version).
    Pour l'instant : formulaire simple sur les champs « méta » du template.
    La gestion fine des appareils/temps/signes viendra dans une étape dédiée.
    """
    template = get_object_or_404(
        EvolutionTemplate.objects.select_related("patient"), pk=pk,
    )
    patient = template.patient

    if request.method == "POST":
        form = EvolutionTemplateForm(request.POST, instance=template)
        if form.is_valid():
            form.save()
            messages.success(request, "Template d'évolution mis à jour.")
            return redirect("evolutions_web:evolution_template_edit", pk=template.pk)
        messages.error(request, "Corrige les erreurs du formulaire.")
    else:
        form = EvolutionTemplateForm(instance=template)

    ctx = {
        "template": template,
        "patient": patient,
        "object": patient,
        "form": form,
        "titre_page": f"Template d'évolution — {template.nom}",
        "url_retour": (
            reverse(
                "parcours_patient_web:hospitalisation_detail",
                args=[patient.pk, template.hospitalisation.pk],
            )
            if template.hospitalisation_id
            else reverse(
                "evolutions_web:patient_evolutions", args=[patient.pk],
            )
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("evolutions", reverse(
                "evolutions_web:patient_evolutions", args=[patient.pk],
            )),
            ("Template d'évolution", None),
        ],
    }
    return render(request, "evolutions/evolution_template_edit.html", ctx)


# ============================================================
#  Création d'une évolution (depuis une hospitalisation)
# ============================================================

def evolution_create(request, hospitalisation_pk):
    """
    Crée une EvolutionInstance rattachée à une Hospitalisation (M10).
    - GET  : sélecteur de template (EvolutionTemplate actifs du patient).
    - POST : crée l'instance, matérialise, redirige vers la saisie.
    """
    hospitalisation = get_object_or_404(
        Hospitalisation.objects.select_related("patient", "admission"),
        pk=hospitalisation_pk,
    )
    patient = hospitalisation.patient

    templates = EvolutionTemplate.objects.filter(
        patient=patient, est_actif=True,
    ).order_by("-est_par_defaut", "nom")

    if request.method == "POST":
        template_id = request.POST.get("template")
        if not template_id:
            messages.error(request, "Choisis un template.")
        else:
            template = get_object_or_404(
                EvolutionTemplate, pk=template_id, patient=patient,
            )
            instance = EvolutionInstance.objects.create(
                patient=patient,
                template=template,
                hospitalisation=hospitalisation,
                cree_par=request.user,
            )
            materialiser_evolution(instance)
            messages.success(request, "Évolution créée.")
            return redirect("evolutions_web:evolution_saisie", pk=instance.pk)

    default_tpl = templates.filter(est_par_defaut=True).first() or templates.first()

    ctx = {
        "hospitalisation": hospitalisation,
        "patient": patient,
        "object": patient,
        "templates": templates,
        "default_tpl_id": default_tpl.pk if default_tpl else None,
        "titre_page": f"Créer une évolution — {hospitalisation}",
        "url_retour": reverse(
            "parcours_patient_web:hospitalisation_detail",
            args=[patient.pk, hospitalisation.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Hospitalisation", reverse(
                "parcours_patient_web:hospitalisation_detail",
                args=[patient.pk, hospitalisation.pk],
            )),
            ("Créer une évolution", None),
        ],
    }
    return render(request, "evolutions/evolution_create.html", ctx)


# ============================================================
#  Suppression d'une évolution
# ============================================================

def evolution_delete(request, pk):
    """
    Confirmation puis suppression d'une EvolutionInstance.
    Redirige vers l'hospitalisation (M10) après suppression.
    """
    instance = get_object_or_404(
        EvolutionInstance.objects.select_related("patient", "hospitalisation", "template"),
        pk=pk,
    )
    patient = instance.patient
    hospitalisation = instance.hospitalisation

    if request.method == "POST":
        instance.delete()
        messages.success(request, "Évolution supprimée.")
        if hospitalisation:
            return redirect(
                "parcours_patient_web:hospitalisation_detail",
                patient_pk=patient.pk, pk=hospitalisation.pk,
            )
        return redirect("evolutions_web:patient_evolutions", patient_pk=patient.pk)

    ctx = {
        "instance": instance,
        "patient": patient,
        "object": patient,
        "titre_page": "Supprimer l'évolution",
        "url_retour": reverse(
            "evolutions_web:evolution_detail", args=[instance.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Évolution", reverse(
                "evolutions_web:evolution_detail", args=[instance.pk],
            )),
            ("Supprimer", None),
        ],
    }
    return render(request, "evolutions/evolution_delete_confirm.html", ctx)


# ============================================================
#  Édition de la structure d'un template d'évolution
#  (3 vues en cascade : template → appareil → temps)
# ============================================================

def evolution_template_edit(request, pk):
    """Édite les méta du template + formset d'appareils."""
    template = get_object_or_404(
        EvolutionTemplate.objects.select_related("patient"), pk=pk,
    )
    patient = template.patient

    if request.method == "POST":
        form = EvolutionTemplateForm(request.POST, instance=template)
        appareils_fs = EvolutionAppareilFormSet(request.POST, instance=template)
        if form.is_valid() and appareils_fs.is_valid():
            form.save()
            appareils_fs.save()
            messages.success(request, "Template mis à jour.")
            return redirect("evolutions_web:evolution_template_edit", pk=template.pk)
        messages.error(request, "Corrige les erreurs.")
    else:
        form = EvolutionTemplateForm(instance=template)
        appareils_fs = EvolutionAppareilFormSet(instance=template)

    ctx = {
        "template": template,
        "patient": patient,
        "object": patient,
        "form": form,
        "appareils_fs": appareils_fs,
        "titre_page": f"Template d'évolution — {template.nom}",
        "url_retour": reverse(
            "evolutions_web:evolution_template_edit", args=[template.pk],
        ),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Template d'évolution", None),
        ],
    }
    return render(request, "evolutions/evolution_template_edit.html", ctx)


def evolution_appareil_edit(request, pk):
    """Édite un appareil (méta) + formset de temps."""
    appareil = get_object_or_404(
        EvolutionAppareilTemplate.objects.select_related("template__patient"), pk=pk,
    )
    template = appareil.template
    patient = template.patient

    if request.method == "POST":
        form = EvolutionAppareilTemplateForm(request.POST, instance=appareil)
        temps_fs = EvolutionTempsFormSet(request.POST, instance=appareil)
        if form.is_valid() and temps_fs.is_valid():
            form.save()
            temps_fs.save()
            messages.success(request, "Appareil mis à jour.")
            return redirect("evolutions_web:evolution_appareil_edit", pk=appareil.pk)
        messages.error(request, "Corrige les erreurs.")
    else:
        form = EvolutionAppareilTemplateForm(instance=appareil)
        temps_fs = EvolutionTempsFormSet(instance=appareil)

    ctx = {
        "appareil": appareil,
        "template": template,
        "patient": patient,
        "object": patient,
        "form": form,
        "temps_fs": temps_fs,
        "titre_page": f"Appareil — {appareil.get_appareil_display()}",
        "url_retour": reverse("evolutions_web:evolution_template_edit", args=[template.pk]),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Template d'évolution", reverse(
                "evolutions_web:evolution_template_edit", args=[template.pk],
            )),
            ("Appareil", None),
        ],
    }
    return render(request, "evolutions/evolution_appareil_edit.html", ctx)


def evolution_temps_edit(request, pk):
    """Édite un temps (méta) + 2 formsets (signes cocher / completer)."""
    temps = get_object_or_404(
        EvolutionTempsTemplate.objects.select_related(
            "appareil_template__template__patient",
        ),
        pk=pk,
    )
    appareil = temps.appareil_template
    template = appareil.template
    patient = template.patient

    if request.method == "POST":
        form = EvolutionTempsTemplateForm(request.POST, instance=temps)
        cocher_fs = EvolutionSigneCocherFormSet(request.POST, instance=temps)
        completer_fs = EvolutionSigneCompleterFormSet(request.POST, instance=temps)
        if form.is_valid() and cocher_fs.is_valid() and completer_fs.is_valid():
            form.save()
            cocher_fs.save()
            completer_fs.save()
            messages.success(request, "Temps mis à jour.")
            return redirect("evolutions_web:evolution_temps_edit", pk=temps.pk)
        messages.error(request, "Corrige les erreurs.")
    else:
        form = EvolutionTempsTemplateForm(instance=temps)
        cocher_fs = EvolutionSigneCocherFormSet(instance=temps)
        completer_fs = EvolutionSigneCompleterFormSet(instance=temps)

    ctx = {
        "temps": temps,
        "appareil": appareil,
        "template": template,
        "patient": patient,
        "object": patient,
        "form": form,
        "cocher_fs": cocher_fs,
        "completer_fs": completer_fs,
        "titre_page": f"Temps — {temps.get_nom_display()}",
        "url_retour": reverse("evolutions_web:evolution_appareil_edit", args=[appareil.pk]),
        "breadcrumb": [
            ("Accueil", reverse("patients_web:accueil")),
            ("Patient", reverse("patients_web:patient_detail", args=[patient.pk])),
            ("Template d'évolution", reverse(
                "evolutions_web:evolution_template_edit", args=[template.pk],
            )),
            ("Appareil", reverse(
                "evolutions_web:evolution_appareil_edit", args=[appareil.pk],
            )),
            ("Temps", None),
        ],
    }
    return render(request, "evolutions/evolution_temps_edit.html", ctx)

