"""
Vues web M11 — traitements (contexte patient).

URLs : /patients/<patient_pk>/traitements/...
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from patients.models import Patient

from .forms_patient import (
    PrescriptionTraitementFormPatient, SuiviTraitementFormPatient,
    TraitementItemInstanceFormSetPatient,
)
from .models import (
    PrescriptionTraitement, SuiviTraitement,
)


def _get_patient(patient_pk):
    return get_object_or_404(Patient, pk=patient_pk)


def _get_patient_objet(model, patient_pk, pk):
    patient = _get_patient(patient_pk)
    objet = get_object_or_404(model, pk=pk, patient=patient)
    return patient, objet


def _ctx_patient_base(patient, *, titre, page_courante=None):
    return {
        'patient': patient,
        'titre': titre,
        'page_courante': page_courante,
        'url_retour': reverse('patients_web:patient_detail', args=[patient.pk]),
        'url_patient_detail': reverse('patients_web:patient_detail', args=[patient.pk]),
    }


@login_required
def patient_traitements(request, patient_pk):
    patient = _get_patient(patient_pk)
    prescriptions_traitement = PrescriptionTraitement.objects.filter(
        patient=patient
    ).order_by('-date_heure')

    return render(request, 'traitements/patient/parcours.html', {
        **_ctx_patient_base(
            patient,
            titre=f"traitements — {patient.nom_complet}",
            page_courante='traitements',
        ),
        'prescriptions_traitement': prescriptions_traitement,
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT (patient)                         ║
# ╚════════════════════════════════════════════════════════════╝

class PTCreateViewPatient(LoginRequiredMixin, CreateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementFormPatient
    template_name = 'traitements/patient/pt_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre="Nouvelle prescription de traitement",
            page_courante='Traitement',
        ))
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSetPatient(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSetPatient(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return redirect('traitements_patient:pt_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PTUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementFormPatient
    template_name = 'traitements/patient/pt_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionTraitement,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier — {self.object}",
            page_courante=str(self.object),
        ))
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSetPatient(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSetPatient(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return redirect('traitements_patient:pt_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PTDetailViewPatient(LoginRequiredMixin, DetailView):
    model = PrescriptionTraitement
    template_name = 'traitements/patient/pt_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionTraitement,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=str(self.object),
            page_courante=str(self.object),
        ))
        ctx['items'] = self.object.items.order_by('nom')
        ctx['url_update'] = 'traitements_patient:pt_update'
        return ctx


class PTDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = PrescriptionTraitement
    template_name = 'traitements/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionTraitement,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse('traitements_patient:patient_traitements',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI TRAITEMENT — vue patient                            ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = SuiviTraitement
    form_class = SuiviTraitementFormPatient
    template_name = 'traitements/patient/suivi_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        patient = self.get_patient()
        obj = get_object_or_404(
            SuiviTraitement,
            pk=self.kwargs['pk'],
            item_instance__prescription__patient=patient,
        )
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        kwargs['item_instance'] = self.object.item_instance
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Suivi — {self.object}",
            page_courante='Suivi',
        ))
        return ctx

    def get_success_url(self):
        messages.success(self.request, 'Suivi mis à jour.')
        return redirect('traitements_patient:pt_detail',
                        patient_pk=self.kwargs['patient_pk'],
                        pk=self.object.item_instance.prescription.pk)


