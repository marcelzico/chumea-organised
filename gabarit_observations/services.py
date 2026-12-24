from django.db import transaction

from observations.models import (
    ObservationAppareilInstance,
    ObservationSigneCocherInstance,
    ObservationSigneCompleterInstance,
    ObservationTempsInstance,
)
from evolutions.models import (
    EvolutionAppareilInstance,
    EvolutionSigneCocherInstance,
    EvolutionSigneCompleterInstance,
    EvolutionTempsInstance,
    EvolutionAppareilTemplate,
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterTemplate,
    EvolutionTemplate,
    EvolutionTempsTemplate,
)
from . models import (
    GabaritTemplate,
)

@transaction.atomic
def materialiser_observation(instance):
    """
    Matérialise (ou complète) la structure d'une ObservationInstance
    à partir de son template. Idempotent à tous les niveaux :
    - crée les appareils-instance manquants,
    - crée les temps-instance manquants,
    - crée les signes-instance manquants.
    Ne recrée jamais ce qui existe déjà (clé = template FK).
    """
    template = instance.template

    for app_tpl in template.appareils.all().order_by("ordre"):
        app_inst, _ = ObservationAppareilInstance.objects.get_or_create(
            instance=instance,
            appareil_template=app_tpl,
            defaults={"ordre": app_tpl.ordre},
        )
        for temps_tpl in app_tpl.temps.all().order_by("ordre"):
            temps_inst, _ = ObservationTempsInstance.objects.get_or_create(
                appareil_instance=app_inst,
                temps_template=temps_tpl,
                defaults={"ordre": temps_tpl.ordre},
            )
            for sc_tpl in temps_tpl.signes_cocher.all().order_by("ordre"):
                ObservationSigneCocherInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=sc_tpl,
                )
            for scom_tpl in temps_tpl.signes_completer.all().order_by("ordre"):
                ObservationSigneCompleterInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=scom_tpl,
                    defaults={"unite": scom_tpl.unite or ""},
                )
    return instance


@transaction.atomic
def materialiser_evolution(instance):
    """Idem materialiser_observation, pour une EvolutionInstance."""
    template = instance.template

    for app_tpl in template.appareils.all().order_by("ordre"):
        app_inst, _ = EvolutionAppareilInstance.objects.get_or_create(
            instance=instance,
            appareil_template=app_tpl,
            defaults={"ordre": app_tpl.ordre},
        )
        for temps_tpl in app_tpl.temps.all().order_by("ordre"):
            temps_inst, _ = EvolutionTempsInstance.objects.get_or_create(
                appareil_instance=app_inst,
                temps_template=temps_tpl,
                defaults={"ordre": temps_tpl.ordre},
            )
            for sc_tpl in temps_tpl.signes_cocher.all().order_by("ordre"):
                EvolutionSigneCocherInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=sc_tpl,
                )
            for scom_tpl in temps_tpl.signes_completer.all().order_by("ordre"):
                EvolutionSigneCompleterInstance.objects.get_or_create(
                    temps_instance=temps_inst,
                    signe_template=scom_tpl,
                    defaults={"unite": scom_tpl.unite or ""},
                )
    return instance


@transaction.atomic
def creer_template_evolution_depuis_gabarit(hospitalisation, gabarit=None, nom=None):
    """
    Crée un EvolutionTemplate pour une Hospitalisation, copié depuis un
    GabaritTemplate (ou vide si aucun gabarit n'est fourni/trouvé).

    - `gabarit` : GabaritTemplate à copier. Si None → premier gabarit actif
      `est_par_defaut=True` (ordre categorie, nom).
    - `nom` : nom du template. Si None → généré depuis la date d'entrée.

    Retourne l'EvolutionTemplate créé.
    """
    if gabarit is None:
        gabarit = (
            GabaritTemplate.objects
            .filter(est_actif=True, est_par_defaut=True)
            .order_by("categorie", "nom")
            .first()
        )

    if nom is None:
        date_str = hospitalisation.date_heure_entree.strftime("%d/%m/%Y")
        nom = f"Évolution — {date_str}"

    template = EvolutionTemplate.objects.create(
        patient=hospitalisation.patient,
        hospitalisation=hospitalisation,
        nom=nom,
        description="",
        version=1,
        est_actif=True,
        est_par_defaut=False,
    )

    if gabarit:
        for app_g in gabarit.appareils.all().order_by("ordre"):
            app_t = EvolutionAppareilTemplate.objects.create(
                template=template,
                appareil=app_g.appareil,
                ordre=app_g.ordre,
                description=app_g.description,
            )
            for temps_g in app_g.temps.all().order_by("ordre"):
                temps_t = EvolutionTempsTemplate.objects.create(
                    appareil_template=app_t,
                    nom=temps_g.nom,
                    ordre=temps_g.ordre,
                    description=temps_g.description,
                )
                for sc_g in temps_g.signes_cocher.all().order_by("ordre"):
                    EvolutionSigneCocherTemplate.objects.create(
                        temps_template=temps_t,
                        nom=sc_g.nom,
                        ordre=sc_g.ordre,
                        description=sc_g.description,
                    )
                for scom_g in temps_g.signes_completer.all().order_by("ordre"):
                    EvolutionSigneCompleterTemplate.objects.create(
                        temps_template=temps_t,
                        nom=scom_g.nom,
                        type_valeur=scom_g.type_valeur,
                        options=scom_g.options or [],
                        unite=scom_g.unite,
                        valeur_min=scom_g.valeur_min,
                        valeur_max=scom_g.valeur_max,
                        ordre=scom_g.ordre,
                        description=scom_g.description,
                    )
    return template

