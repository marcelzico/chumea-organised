"""
Vues web M10 — admission (contexte patient) — VERSION CORRIGÉE.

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
    AdmissionFormPatient,
    EpisodeATUFormPatient, 
)
from .models import (
    Admission, EpisodeATU
)

from observations.models import ObservationInstance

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
        'url_retour': reverse('admission_patient_web:patient_parcours', args=[patient.pk]),
        'url_patient_detail': reverse('patients_web:patient_detail', args=[patient.pk]),
    }


# ╔════════════════════════════════════════════════════════════╗
# ║  PAGE PRINCIPALE — admission du patient                      ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def patient_parcours(request, patient_pk):
    patient = _get_patient(patient_pk)
    episodes = EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
    admissions = Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
    
    return render(request, 'admission/patient/admission.html', {
        **_ctx_patient_base(
            patient,
            titre=f"admission — {patient.nom_complet}",
            page_courante='admission',
        ),
        'episodes': episodes,
        'admissions': admissions,
        
        'url_atu_create': 'admission_patient_web:atu_create',
        'url_admission_create': 'admission_patient_web:admission_create',
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU — CRUD scopé patient                           ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUCreateViewPatient(LoginRequiredMixin, CreateView):
    model = EpisodeATU
    form_class = EpisodeATUFormPatient
    template_name = 'admission/patient/atu_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Épisode ATU créé.')
        return reverse('admission_patient_web:atu_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvel épisode ATU — {patient.nom_complet}",
            page_courante='Nouvel ATU',
        ))
        return ctx


class EpisodeATUUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = EpisodeATU
    form_class = EpisodeATUFormPatient
    template_name = 'admission/patient/atu_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, ep = _get_patient_atu(self.kwargs['patient_pk'], self.kwargs['pk'])
        return ep

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Épisode ATU modifié.')
        return reverse('admission_patient_web:atu_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier ATU — {patient.nom_complet}",
            page_courante='Modifier ATU',
        ))
        return ctx


class EpisodeATUDetailViewPatient(LoginRequiredMixin, DetailView):
    model = EpisodeATU
    template_name = 'admission/patient/atu_detail.html'

    def get_object(self, queryset=None):
        _, ep = _get_patient_atu(self.kwargs['patient_pk'], self.kwargs['pk'])
        return ep

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"ATU — {self.object}",
            page_courante=f"ATU {self.object.date_heure_arrivee:%d/%m/%Y %H:%M}",
        ))
        ctx.update({
            # URLs scopées patient avec paramètres (pour {% url ... patient.pk object.pk %})
            'url_update': 'admission_patient_web:atu_update',
            'url_clore': 'admission_patient_web:atu_clore',
            'url_admission_create': 'admission_patient_web:admission_create_from_atu',
            'url_deces_create': 'admission_patient_web:deces_create_from_atu',
            'url_audio_upload': 'admission_patient_web:atu_audio_upload',
            'peut_clore': self.object.statut_episode == 'en_cours',
            'admissions': self.object.admissions.order_by('-date_heure_admission'),
            'deces': self.object.deces.order_by('-date_heure_deces'),
        })
        return ctx


@login_required
def atu_clore(request, patient_pk, pk):
    if request.method != 'POST':
        return redirect('admission_patient_web:atu_detail', patient_pk=patient_pk, pk=pk)
    _, ep = _get_patient_atu(patient_pk, pk)
    ep.clore()
    messages.success(request, 'Épisode ATU clôturé.')
    return redirect('admission_patient_web:atu_detail', patient_pk=patient_pk, pk=pk)


@login_required
def atu_audio_upload(request, patient_pk, pk):
    """Upload audio scopé patient."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST requis'}, status=405)
    _, ep = _get_patient_atu(patient_pk, pk)
    fichier = request.FILES.get('audio')
    if not fichier:
        return JsonResponse({'error': 'Fichier audio manquant'}, status=400)
    if fichier.size > 50 * 1024 * 1024:
        return JsonResponse({'error': 'Fichier trop volumineux (50 Mo max)'}, status=400)
    ep.enregistrement = fichier
    ep.save(update_fields=['enregistrement', 'updated_at'])
    return JsonResponse({'status': 'ok', 'url': ep.enregistrement.url})


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION — CRUD scopé patient                             ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionCreateViewPatient(LoginRequiredMixin, CreateView):
    model = Admission
    form_class = AdmissionFormPatient
    template_name = 'admission/patient/admission_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'episode_pk' in self.kwargs:
            initial['episode_atu'] = self.kwargs['episode_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_utilisateur_enregistreur = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Admission créée.')
        return reverse('admission_patient_web:admission_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle admission — {patient.nom_complet}",
            page_courante='Nouvelle admission',
        ))
        return ctx


class AdmissionUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = Admission
    form_class = AdmissionFormPatient
    template_name = 'admission/patient/admission_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Admission, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Admission modifiée.')
        return reverse('admission_patient_web:admission_detail', kwargs={
            'patient_pk': self.kwargs['patient_pk'],
            'pk': self.object.pk,
        })

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier admission {self.object.numero_admission}",
            page_courante=self.object.numero_admission,
        ))
        return ctx


class AdmissionDetailViewPatient(LoginRequiredMixin, DetailView):
    model = Admission
    template_name = 'admission/patient/admission_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Admission, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Admission {self.object.numero_admission}",
            page_courante=self.object.numero_admission,
        ))

        # ── M08 : observation initiale rattachée à cette admission ──
        observation_initiale = (
            ObservationInstance.objects
            .select_related("template", "cree_par")
            .prefetch_related(
                "appareils__appareil_template",
                "appareils__temps__temps_template",
                "appareils__temps__signes_cocher__signe_template",
                "appareils__temps__signes_completer__signe_template",
            )
            .filter(admission=self.object)
            .first()
        )

        ctx.update({
            'url_update': 'admission_patient_web:admission_update',
            'url_valider': 'admission_patient_web:admission_valider',
            'url_hospitalisation_create': 'admission_patient_web:hospitalisation_create_from_admission',
            'url_sortie_create': 'admission_patient_web:sortie_create_from_admission',
            'peut_valider': self.object.statut != 'valide',
            'hospitalisations': self.object.hospitalisations.order_by('-date_heure_entree'),
            'sorties': self.object.sorties.order_by('-date_heure'),
            # M08
            'observation_initiale': observation_initiale,
        })
        return ctx


@login_required
def admission_valider(request, patient_pk, pk):
    if request.method != 'POST':
        return redirect('admission_patient_web:admission_detail',
                        patient_pk=patient_pk, pk=pk)
    _, ad = _get_patient_objet(Admission, patient_pk, pk)
    ad.valider(utilisateur=request.user)
    messages.success(request, 'Admission validée.')
    return redirect('admission_patient_web:admission_detail',
                    patient_pk=patient_pk, pk=pk)
