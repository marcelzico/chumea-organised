"""
Vues dédiées à l'intégration du module nutrition dans la fiche patient.
Séparées de views_web.py pour ne pas polluer le CRUD générique.

Principe : le patient est fixé par l'URL (/vaccinations/patient/<uuid>/...).
Les formulaires utilisés (*PatientForm) n'exposent PAS le champ 'patient',
et form_valid() injecte patient + cree_par sur l'instance.
"""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, View, DeleteView

from patients.models import Patient
from .models import VaccinationPev, VaccinationHorsPev
from .forms_patient import (
    VaccinationPevPatientForm, VaccinationHorsPevPatientForm,
)


# ===========================================================================
# Helpers
# ===========================================================================
def _url_patient_detail(patient_pk):
    """URL résolue vers le détail patient, onglet nutrition."""
    return reverse('patients_web:patient_detail', args=[patient_pk]) + '?onglet=nutrition'


def _contexte_retour(patient, titre, breadcrumb_extra=None):
    """Contexte commun pour les formulaires de création/édition."""
    bc = [
        ('Patients', reverse('patients_web:patient_liste')),
        (patient.nom_complet, reverse('patients_web:patient_detail', args=[patient.pk])),
        ('Nutrition', reverse('patients_web:patient_detail', args=[patient.pk]) + '?onglet=nutrition'),
    ]
    if breadcrumb_extra:
        bc.append(breadcrumb_extra)
    return {
        'patient': patient,
        'titre': titre,
        'url_retour': _url_patient_detail(patient.pk),
        'breadcrumb_items': bc,
    }


# ===========================================================================
# Récap nutrition d'un patient (HTML ou JSON)
# ===========================================================================
class PatientVaccinationDetailView(LoginRequiredMixin, View):
    """
    GET /vaccinations/patient/<uuid:patient_pk>/
      - ?format=json → JSON (pour AJAX depuis patients/detail.html)
      - sinon → HTML (page autonome)
    """

    def get(self, request, patient_pk):
        patient = get_object_or_404(Patient, pk=patient_pk)
        vaccination_pev = VaccinationPev.objects.filter(patient=patient).first()
        vaccinations_hors_pev = VaccinationHorsPev.objects.filter(patient=patient).order_by('-date')

        if request.GET.get('format') == 'json':
            return JsonResponse({
                'patient': {
                    'id': str(patient.pk),
                    'numero_patient': patient.numero_patient,
                    'nom_complet': patient.nom_complet,
                },
                'vaccination_pev': {
                    'id': str(vaccination_pev.pk),
                    'carnet_ref': vaccination_pev.carnet_ref,
                    'conclusion': vaccination_pev.get_conclusion_display(),
                    'url_detail': reverse('vaccinations_web:vaccination_pev_detail', args=[vaccination_pev.pk]),
                } if vaccination_pev else None,
                'vaccinations_hors_pev': [
                    {
                        'id': str(v.pk),
                        'vaccin': v.vaccin,
                        'dose_recu': v.dose_recu,
                        'dose_total_prevu': v.dose_total_prevu,
                        'date': v.date.isoformat() if v.date else None,
                        'url_detail': reverse('vaccinations_web:vaccination_hors_pev_detail', args=[v.pk]),
                    } for v in vaccinations_hors_pev
                ],
            })

        ctx = {
            'patient': patient,
            'titre': f'Nutrition — {patient.nom_complet}',
            'url_retour': reverse('patients_web:patient_detail', args=[patient.pk]),
            'vaccination_pev': vaccination_pev,
            'vaccinations_hors_pev': vaccinations_hors_pev,
            'breadcrumb_items': [
                ('Patients', reverse('patients_web:patient_liste')),
                (patient.nom_complet, reverse('patients_web:patient_detail', args=[patient.pk])),
                ('Nutrition', None),
            ],
        }
        return render(request, 'vaccinations/patient_nutrition.html', ctx)



# ===========================================================================
# VaccinationPev — création / édition depuis fiche patient
# ===========================================================================
class PatientVaccinationPevCreateView(LoginRequiredMixin, CreateView):
    model = VaccinationPev
    form_class = VaccinationPevPatientForm
    template_name = 'vaccinations/vaccination_pev_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV enregistrée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Nouvelle vaccination PEV', ('Nouveau', None)))
        return ctx


class PatientVaccinationPevUpdateView(LoginRequiredMixin, UpdateView):
    model = VaccinationPev
    form_class = VaccinationPevPatientForm
    template_name = 'vaccinations/vaccination_pev_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return VaccinationPev.objects.filter(patient=self.patient)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV modifiée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, f'Modifier — {self.patient.nom_complet}', ('Modifier', None)))
        return ctx


# ===========================================================================
# VaccinationHorsPev — création depuis fiche patient
# ===========================================================================
class PatientVaccinationHorsPevCreateView(LoginRequiredMixin, CreateView):
    model = VaccinationHorsPev
    form_class = VaccinationHorsPevPatientForm
    template_name = 'vaccinations/vaccination_hors_pev_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination hors PEV enregistrée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Nouvelle vaccination hors PEV', ('Nouveau', None)))
        return ctx



# ===========================================================================
# Suppressions inline (depuis fiche patient)
# ===========================================================================

class PatientVaccinationPevDeleteView(LoginRequiredMixin, DeleteView):
    model = VaccinationPev
    template_name = 'vaccinations/confirm_delete.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return VaccinationPev.objects.filter(patient=self.patient)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV supprimée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Supprimer — Vaccination PEV', ('Supprimer', None)))
        return ctx


class PatientVaccinationHorsPevDeleteView(LoginRequiredMixin, DeleteView):
    model = VaccinationHorsPev
    template_name = 'vaccinations/confirm_delete.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return VaccinationHorsPev.objects.filter(patient=self.patient)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination hors PEV supprimée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Supprimer — Vaccination hors PEV', ('Supprimer', None)))
        return ctx