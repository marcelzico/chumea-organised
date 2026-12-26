"""
Vues web M10 — hospitalisation (contexte patient) — VERSION CORRIGÉE.

Corrections appliquées :
- URLs `*_from_atu`, `*_from_admission`, `*_from_hosp` utilisées dans les
  contextes (au lieu des noms génériques `*_create`) pour que les templates
  puissent passer les 2 arguments (patient_pk + objet_pk).
- `url_retour` ajouté systématiquement dans `get_context_data` des vues
  Create/Update/Detail.
- `patient` ajouté dans le contexte de tous les templates.
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView

from patients.models import Patient

from .forms_patient import (
    DecesFormPatient,
    HospitalisationFormPatient,
    SortieFormPatient,
)
from .models import (
    Deces, Hospitalisation, Sortie,
)

from gabarit_observations.services import creer_template_evolution_depuis_gabarit

# ╔════════════════════════════════════════════════════════════╗
# ║  UTILITAIRES — contrôle d'appartenance au patient           ║
# ╚════════════════════════════════════════════════════════════╝

def _get_patient(patient_pk):
    return get_object_or_404(Patient, pk=patient_pk)


def _get_patient_objet(model, patient_pk, pk):
    """Retourne (patient, objet) — 404 si l'objet n'appartient pas au patient."""
    patient = _get_patient(patient_pk)
    objet = get_object_or_404(model, pk=pk, patient=patient)
    return patient, objet


def _get_patient_atu(patient_pk, pk):
    """EpisodeATU n'a pas de champ `patient` direct → passe par `visite__patient`."""
    patient = _get_patient(patient_pk)
    ep = get_object_or_404(EpisodeATU, pk=pk, visite__patient=patient)
    return patient, ep


def _ctx_patient_base(patient, *, titre, page_courante=None):
    """Contexte commun pour les templates patient-context."""
    return {
        'patient': patient,
        'titre': titre,
        'page_courante': page_courante,
        'url_retour': reverse('hospitalisation_patient_web:patient_parcours', args=[patient.pk]),
        'url_patient_detail': reverse('patients_web:patient_detail', args=[patient.pk]),
    }


# ╔════════════════════════════════════════════════════════════╗
# ║  PAGE PRINCIPALE — hospitalisation du patient                      ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def patient_parcours(request, patient_pk):
    patient = _get_patient(patient_pk)
    hospitalisations = Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
    hospitalisations_actives = hospitalisations.filter(date_heure_sortie__isnull=True)
    sorties = Sortie.objects.filter(patient=patient).order_by('-date_heure')
    deces = Deces.objects.filter(patient=patient).order_by('-date_heure_deces')

    return render(request, 'hospitalisation/patient/hospitalisation.html', {
        **_ctx_patient_base(
            patient,
            titre=f"hospitalisation — {patient.nom_complet}",
            page_courante='hospitalisation',
        ),
        'hospitalisations': hospitalisations,
        'hospitalisations_actives': hospitalisations_actives,
        'sorties': sorties,
        'deces': deces,
        'url_atu_create': 'hospitalisation_patient_web:atu_create',
        'url_admission_create': 'hospitalisation_patient_web:admission_create',
        'url_hospitalisation_create': 'hospitalisation_patient_web:hospitalisation_create',
        'url_sortie_create': 'hospitalisation_patient_web:sortie_create',
        'url_deces_create': 'hospitalisation_patient_web:deces_create',
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION — CRUD scopé patient                       ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationCreateViewPatient(LoginRequiredMixin, CreateView):
    model = Hospitalisation
    form_class = HospitalisationFormPatient
    template_name = 'hospitalisation/patient/hospitalisation_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            initial['admission'] = self.kwargs['admission_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_utilisateur_validateur = self.request.user
        response = super().form_valid(form)

        # ── M08 : créer automatiquement le template d'évolution ──
        creer_template_evolution_depuis_gabarit(self.object)

        return response

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation créée.')
        return reverse('hospitalisation_patient_web:hospitalisation_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle hospitalisation — {patient.nom_complet}",
            page_courante='Nouvelle hospitalisation',
        ))
        return ctx
    

class HospitalisationUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = Hospitalisation
    form_class = HospitalisationFormPatient
    template_name = 'hospitalisation/patient/hospitalisation_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Hospitalisation, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation modifiée.')
        return reverse('hospitalisation_patient_web:hospitalisation_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier hospitalisation — {patient.nom_complet}",
            page_courante='Modifier hospitalisation',
        ))
        return ctx


class HospitalisationDetailViewPatient(LoginRequiredMixin, DetailView):
    model = Hospitalisation
    template_name = 'hospitalisation/patient/hospitalisation_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Hospitalisation, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Hospitalisation — {patient.nom_complet}",
            page_courante='Hospitalisation',
        ))
        ctx.update({
            'url_update': 'hospitalisation_patient_web:hospitalisation_update',
            'url_sortir': 'hospitalisation_patient_web:hospitalisation_sortir',
            'url_sortie_create': 'hospitalisation_patient_web:sortie_create_from_hosp',
            'url_deces_create': 'hospitalisation_patient_web:deces_create_from_hosp',
            'est_active': self.object.est_active(),
            'mouvements': self.object.mouvements.order_by('-date_heure'),
            'sorties': self.object.sorties.order_by('-date_heure'),
            'deces': self.object.deces.order_by('-date_heure_deces'),
            # M08 : évolutions rattachées à cette hospitalisation
            'evolutions': (
                self.object.evolution_instances
                .select_related('template')
                .order_by('-date_heure')
            ),
        })
        return ctx


@login_required
def hospitalisation_sortir(request, patient_pk, pk):
    if request.method != 'POST':
        return redirect('hospitalisation_patient_web:hospitalisation_detail',
                        patient_pk=patient_pk, pk=pk)
    _, h = _get_patient_objet(Hospitalisation, patient_pk, pk)
    h.sortir(utilisateur=request.user)
    messages.success(request, 'Hospitalisation clôturée. Lit libéré.')
    return redirect('hospitalisation_patient_web:hospitalisation_detail',
                    patient_pk=patient_pk, pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE — CRUD scopé patient                                ║
# ╚════════════════════════════════════════════════════════════╝

class SortieCreateViewPatient(LoginRequiredMixin, CreateView):
    model = Sortie
    form_class = SortieFormPatient
    template_name = 'hospitalisation/patient/sortie_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        if 'admission_pk' in self.kwargs:
            initial['admission'] = self.kwargs['admission_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Sortie enregistrée.')
        return reverse('hospitalisation_patient_web:sortie_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle sortie — {patient.nom_complet}",
            page_courante='Nouvelle sortie',
        ))
        return ctx


class SortieDetailViewPatient(LoginRequiredMixin, DetailView):
    model = Sortie
    template_name = 'hospitalisation/patient/sortie_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Sortie, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Sortie — {patient.nom_complet}",
            page_courante='Sortie',
        ))
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS — CRUD scopé patient                                 ║
# ╚════════════════════════════════════════════════════════════╝

class DecesCreateViewPatient(LoginRequiredMixin, CreateView):
    model = Deces
    form_class = DecesFormPatient
    template_name = 'hospitalisation/patient/deces_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'episode_pk' in self.kwargs:
            initial['episode_atu'] = self.kwargs['episode_pk']
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Décès enregistré.')
        return reverse('hospitalisation_patient_web:deces_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouveau décès — {patient.nom_complet}",
            page_courante='Nouveau décès',
        ))
        return ctx


class DecesDetailViewPatient(LoginRequiredMixin, DetailView):
    model = Deces
    template_name = 'hospitalisation/patient/deces_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Deces, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Décès — {patient.nom_complet}",
            page_courante='Décès',
        ))
        return ctx


