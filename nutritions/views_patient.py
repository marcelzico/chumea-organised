"""
Vues dédiées à l'intégration du module nutrition dans la fiche patient.
Séparées de views_web.py pour ne pas polluer le CRUD générique.

Principe : le patient est fixé par l'URL (/nutritions/patient/<uuid>/...).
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
from .models import Allaitement, Alimentation
from .forms_patient import (
    AllaitementPatientForm, AlimentationPatientForm,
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
class PatientNutritionDetailView(LoginRequiredMixin, View):
    """
    GET /nutritions/patient/<uuid:patient_pk>/
      - ?format=json → JSON (pour AJAX depuis patients/detail.html)
      - sinon → HTML (page autonome)
    """

    def get(self, request, patient_pk):
        patient = get_object_or_404(Patient, pk=patient_pk)
        allaitement = Allaitement.objects.filter(patient=patient).first()
        alimentations = Alimentation.objects.filter(patient=patient).order_by('-created_at')

        if request.GET.get('format') == 'json':
            return JsonResponse({
                'patient': {
                    'id': str(patient.pk),
                    'numero_patient': patient.numero_patient,
                    'nom_complet': patient.nom_complet,
                },
                'allaitement': {
                    'id': str(allaitement.pk),
                    'type': allaitement.get_type_allaitement_display(),
                    'age_diversification': allaitement.age_diversification,
                    'age_sevrage': allaitement.age_sevrage,
                    'url_detail': reverse('nutritions_web:allaitement_detail', args=[allaitement.pk]),
                } if allaitement else None,
    
                'alimentations': [
                    {
                        'id': str(a.pk),
                        'type_alimentation': a.type_alimentation,
                        'conclusion': a.get_conclusion_display() if a.conclusion else None,
                        'created_at': a.created_at.isoformat(),
                        'url_detail': reverse('nutritions_web:alimentation_detail', args=[a.pk]),
                    } for a in alimentations
                ],
            })

        ctx = {
            'patient': patient,
            'titre': f'Nutrition — {patient.nom_complet}',
            'url_retour': reverse('patients_web:patient_detail', args=[patient.pk]),
            'allaitement': allaitement,
            'alimentations': alimentations,
            'breadcrumb_items': [
                ('Patients', reverse('patients_web:patient_liste')),
                (patient.nom_complet, reverse('patients_web:patient_detail', args=[patient.pk])),
                ('Nutrition', None),
            ],
        }
        return render(request, 'nutritions/patient_nutrition.html', ctx)


# ===========================================================================
# Allaitement — création / édition depuis fiche patient
# ===========================================================================
class PatientAllaitementCreateView(LoginRequiredMixin, CreateView):
    model = Allaitement
    form_class = AllaitementPatientForm
    template_name = 'nutritions/allaitement_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Allaitement enregistré.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Nouvel allaitement', ('Nouveau', None)))
        return ctx


class PatientAllaitementUpdateView(LoginRequiredMixin, UpdateView):
    model = Allaitement
    form_class = AllaitementPatientForm
    template_name = 'nutritions/allaitement_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Allaitement.objects.filter(patient=self.patient)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Allaitement modifié.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, f'Modifier — {self.patient.nom_complet}', ('Modifier', None)))
        return ctx


# ===========================================================================
# Alimentation — création depuis fiche patient
# ===========================================================================
class PatientAlimentationCreateView(LoginRequiredMixin, CreateView):
    model = Alimentation
    form_class = AlimentationPatientForm
    template_name = 'nutritions/alimentation_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Alimentation enregistrée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Nouvelle alimentation', ('Nouveau', None)))
        return ctx



# ===========================================================================
# Suppressions inline (depuis fiche patient)
# ===========================================================================
class PatientAllaitementDeleteView(LoginRequiredMixin, DeleteView):
    model = Allaitement
    template_name = 'nutritions/confirm_delete.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Allaitement.objects.filter(patient=self.patient)

    def get_success_url(self):
        messages.success(self.request, 'Allaitement supprimé.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Supprimer — Allaitement', ('Supprimer', None)))
        return ctx


class PatientAlimentationDeleteView(LoginRequiredMixin, DeleteView):
    model = Alimentation
    template_name = 'nutritions/confirm_delete.html'

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs['patient_pk'])
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Alimentation.objects.filter(patient=self.patient)

    def get_success_url(self):
        messages.success(self.request, 'Alimentation supprimée.')
        return _url_patient_detail(self.patient.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(_contexte_retour(self.patient, 'Supprimer — Alimentation', ('Supprimer', None)))
        return ctx


