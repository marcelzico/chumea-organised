"""
Vues web M11 — paracliniques (contexte patient).

URLs : /patients/<patient_pk>/paracliniques/...
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from patients.models import Patient

from .forms_patient import (
    ExamenItemAdmissionFormSetPatient, ExamenItemConsultationFormSetPatient,
    ExamenItemResultatAdmissionFormPatient, ExamenItemResultatConsultationFormPatient,
    PrelevementExamenAdmissionFormSetPatient, PrelevementExamenConsultationFormSetPatient,
    PrescriptionExamenConsultationFormPatient, PrescriptionExamenAdmissionFormPatient,
)
from .models import (
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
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


# ╔════════════════════════════════════════════════════════════╗
# ║  PAGE PRINCIPALE — paracliniques du patient                        ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def patient_paracliniques(request, patient_pk):
    patient = _get_patient(patient_pk)
    prescriptions_examens_consultation = PrescriptionExamenConsultation.objects.filter(
        patient=patient
    ).order_by('-date_heure_prescription')
    prescriptions_examens_admission = PrescriptionExamenAdmission.objects.filter(
        patient=patient
    ).order_by('-date_heure_prescription')
    
    return render(request, 'paracliniques/patient/parcours.html', {
        **_ctx_patient_base(
            patient,
            titre=f"paracliniques — {patient.nom_complet}",
            page_courante='paracliniques',
        ),
        'prescriptions_examens_consultation': prescriptions_examens_consultation,
        'prescriptions_examens_admission': prescriptions_examens_admission,
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN CONSULTATION (patient)                ║
# ╚════════════════════════════════════════════════════════════╝

class PECCreateViewPatient(LoginRequiredMixin, CreateView):
    model = PrescriptionExamenConsultation
    form_class = PrescriptionExamenConsultationFormPatient
    template_name = 'paracliniques/patient/pec_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'visite_pk' in self.kwargs:
            initial['visite'] = self.kwargs['visite_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle prescription d'examen (consultation)",
            page_courante='Examen (consultation)',
        ))
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemConsultationFormSetPatient(self.request.POST, instance=getattr(self, 'object', None))
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSetPatient(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ExamenItemConsultationFormSetPatient(instance=None)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSetPatient(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = ExamenItemConsultationFormSetPatient(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenConsultationFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return redirect('paracliniques_patient:pec_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PECUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = PrescriptionExamenConsultation
    form_class = PrescriptionExamenConsultationFormPatient
    template_name = 'paracliniques/patient/pec_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenConsultation,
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
            ctx['items_formset'] = ExamenItemConsultationFormSetPatient(self.request.POST, instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSetPatient(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ExamenItemConsultationFormSetPatient(instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSetPatient(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ExamenItemConsultationFormSetPatient(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenConsultationFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return redirect('paracliniques_patient:pec_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PECDetailViewPatient(LoginRequiredMixin, DetailView):
    model = PrescriptionExamenConsultation
    template_name = 'paracliniques/patient/pec_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenConsultation,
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
        ctx['prelevements'] = self.object.prelevements.order_by('-date_heure')
        ctx['url_update'] = 'paracliniques_patient:pec_update'
        return ctx


class PECDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = PrescriptionExamenConsultation
    template_name = 'paracliniques/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenConsultation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse('paracliniques_patient:patient_paracliniques',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN ADMISSION (patient)                   ║
# ╚════════════════════════════════════════════════════════════╝

class PEACreateViewPatient(LoginRequiredMixin, CreateView):
    model = PrescriptionExamenAdmission
    form_class = PrescriptionExamenAdmissionFormPatient
    template_name = 'paracliniques/patient/pea_form.html'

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

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle prescription d'examen (admission)",
            page_courante='Examen (admission)',
        ))
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemAdmissionFormSetPatient(self.request.POST, instance=getattr(self, 'object', None))
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSetPatient(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ExamenItemAdmissionFormSetPatient(instance=None)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSetPatient(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = ExamenItemAdmissionFormSetPatient(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenAdmissionFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return redirect('paracliniques_patient:pea_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PEAUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = PrescriptionExamenAdmission
    form_class = PrescriptionExamenAdmissionFormPatient
    template_name = 'paracliniques/patient/pea_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenAdmission,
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
            ctx['items_formset'] = ExamenItemAdmissionFormSetPatient(self.request.POST, instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSetPatient(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ExamenItemAdmissionFormSetPatient(instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSetPatient(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ExamenItemAdmissionFormSetPatient(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenAdmissionFormSetPatient(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return redirect('paracliniques_patient:pea_detail',
                        patient_pk=self.kwargs['patient_pk'], pk=self.object.pk)


class PEADetailViewPatient(LoginRequiredMixin, DetailView):
    model = PrescriptionExamenAdmission
    template_name = 'paracliniques/patient/pea_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenAdmission,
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
        ctx['prelevements'] = self.object.prelevements.order_by('-date_heure')
        ctx['url_update'] = 'paracliniques_patient:pea_update'
        return ctx


class PEADeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = PrescriptionExamenAdmission
    template_name = 'paracliniques/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(PrescriptionExamenAdmission,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse('paracliniques_patient:patient_paracliniques',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTATS — édition patient                              ║
# ╚════════════════════════════════════════════════════════════╝

class ResultatConsultationUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = ExamenItemResultatConsultation
    form_class = ExamenItemResultatConsultationFormPatient
    template_name = 'paracliniques/patient/resultat_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        patient = self.get_patient()
        obj = get_object_or_404(
            ExamenItemResultatConsultation,
            pk=self.kwargs['pk'],
            examen_item__prescription__patient=patient,
        )
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Résultat — {self.object.examen_item.nom}",
            page_courante='Résultat',
        ))
        return ctx

    def get_success_url(self):
        messages.success(self.request, 'Résultat enregistré.')
        return redirect('paracliniques_patient:pec_detail',
                        patient_pk=self.kwargs['patient_pk'],
                        pk=self.object.examen_item.prescription.pk)


class ResultatAdmissionUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = ExamenItemResultatAdmission
    form_class = ExamenItemResultatAdmissionFormPatient
    template_name = 'paracliniques/patient/resultat_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        patient = self.get_patient()
        obj = get_object_or_404(
            ExamenItemResultatAdmission,
            pk=self.kwargs['pk'],
            examen_item__prescription__patient=patient,
        )
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Résultat — {self.object.examen_item.nom}",
            page_courante='Résultat',
        ))
        return ctx

    def get_success_url(self):
        messages.success(self.request, 'Résultat enregistré.')
        return redirect('paracliniques_patient:pea_detail',
                        patient_pk=self.kwargs['patient_pk'],
                        pk=self.object.examen_item.prescription.pk)


