"""
Vues web M10 — parcours (version remaniée).
Pattern identique à patients/views_web.py (import/export factorisés, URL résolues).
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from core.forms import SearchForm
from core.imports import (
    executer_import, exporter_csv, exporter_lignes, exporter_xlsx, valider_import,
)

from .forms import (
    COLONNES_IMPORT_EXPORT, DecesForm, DecesImportForm,
    ExportForm, FK_CONFIG,
    HospitalisationForm, HospitalisationImportForm,
    ImportFileForm,
    MouvementPatientForm, ORDRE_EXPORT, SortieForm, SortieImportForm,
    exemple_ligne_pour,
)
from .models import (
    Deces, Hospitalisation,
    MouvementPatient, Sortie,
)
from admission.models import Admission

# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'hospitalisation/accueil.html', {
        'titre': 'Parcours patient',
        'breadcrumb': [('Parcours', None)],
        'stats': {
            'hospitalisations_actives': Hospitalisation.objects.filter(
                date_heure_sortie__isnull=True
            ).count(),
            'sorties': Sortie.objects.count(),
            'deces': Deces.objects.count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION — CRUD                                    ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationListView(LoginRequiredMixin, ListView):
    model = Hospitalisation
    template_name = 'hospitalisation/hospitalisation_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_entree',)

    def get_queryset(self):
        qs = Hospitalisation.objects.select_related('patient', 'service', 'chambre', 'lit')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
            )
        actif = self.request.GET.get('actif')
        if actif == '1':
            qs = qs.filter(date_heure_sortie__isnull=True)
        elif actif == '0':
            qs = qs.filter(date_heure_sortie__isnull=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'actif_filtre': self.request.GET.get('actif', ''),
            'titre': 'Hospitalisations',
            'url_create': 'hospitalisation_web:hospitalisation_create',
            'url_update': 'hospitalisation_web:hospitalisation_update',
            'url_delete': 'hospitalisation_web:hospitalisation_delete',
            'url_detail': 'hospitalisation_web:hospitalisation_detail',
            'url_import': 'hospitalisation_web:hospitalisation_import',
            'url_export': 'hospitalisation_web:hospitalisation_export',
            'breadcrumb': [
                ('Parcours', reverse('hospitalisation_web:accueil')),
                ('Hospitalisations', None),
            ],
        })
        return ctx


class HospitalisationCreateView(LoginRequiredMixin, CreateView):
    model = Hospitalisation
    form_class = HospitalisationForm
    template_name = 'hospitalisation/hospitalisation_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            ad = get_object_or_404(Admission, pk=self.kwargs['admission_pk'])
            initial['admission'] = ad.pk
            initial['patient'] = ad.patient_id
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation créée.')
        return reverse('hospitalisation_web:hospitalisation_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_utilisateur_validateur = self.request.user
        return super().form_valid(form)


class HospitalisationUpdateView(LoginRequiredMixin, UpdateView):
    model = Hospitalisation
    form_class = HospitalisationForm
    template_name = 'hospitalisation/hospitalisation_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation modifiée.')
        return reverse('hospitalisation_web:hospitalisation_detail', kwargs={'pk': self.object.pk})


class HospitalisationDeleteView(LoginRequiredMixin, DeleteView):
    model = Hospitalisation
    template_name = 'hospitalisation/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation supprimée.')
        return reverse_lazy('hospitalisation_web:hospitalisation_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class HospitalisationDetailView(LoginRequiredMixin, DetailView):
    model = Hospitalisation
    template_name = 'hospitalisation/hospitalisation_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Hospitalisation — {self.object.patient.nom_complet}",
            'url_retour': reverse('hospitalisation_web:hospitalisation_liste'),
            'url_update': 'hospitalisation_web:hospitalisation_update',
            'url_delete': 'hospitalisation_web:hospitalisation_delete',
            'mouvements': self.object.mouvements.order_by('-date_heure'),
            'sorties': self.object.sorties.order_by('-date_heure'),
            'deces': self.object.deces.order_by('-date_heure_deces'),
            'est_active': self.object.est_active(),
            'url_sortir': 'hospitalisation_web:hospitalisation_sortir',
            'url_mouvement_create': 'hospitalisation_web:mouvement_create',
            'url_sortie_create': 'hospitalisation_web:sortie_create',
            'url_deces_create': 'hospitalisation_web:deces_create',
        })
        return ctx


@login_required
def hospitalisation_sortir(request, pk):
    if request.method != 'POST':
        return redirect('hospitalisation_web:hospitalisation_detail', pk=pk)
    hosp = get_object_or_404(Hospitalisation, pk=pk)
    hosp.sortir(utilisateur=request.user)
    messages.success(request, 'Hospitalisation clôturée. Lit libéré.')
    return redirect('hospitalisation_web:hospitalisation_detail', pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE — CRUD                                             ║
# ╚════════════════════════════════════════════════════════════╝

class SortieCreateView(LoginRequiredMixin, CreateView):
    model = Sortie
    form_class = SortieForm
    template_name = 'hospitalisation/sortie_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            ad = get_object_or_404(Admission, pk=self.kwargs['admission_pk'])
            initial['admission'] = ad.pk
            initial['patient'] = ad.patient_id
        if 'hospitalisation_pk' in self.kwargs:
            hosp = get_object_or_404(Hospitalisation, pk=self.kwargs['hospitalisation_pk'])
            initial['hospitalisation'] = hosp.pk
            initial['patient'] = hosp.patient_id
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Sortie enregistrée.')
        return reverse('hospitalisation_web:sortie_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle sortie'
        ctx['url_retour'] = reverse('hospitalisation_web:hospitalisation_liste')
        return ctx


class SortieUpdateView(LoginRequiredMixin, UpdateView):
    model = Sortie
    form_class = SortieForm
    template_name = 'hospitalisation/sortie_form.html'

    def get_success_url(self):
        return reverse('hospitalisation_web:sortie_detail', kwargs={'pk': self.object.pk})


class SortieDetailView(LoginRequiredMixin, DetailView):
    model = Sortie
    template_name = 'hospitalisation/sortie_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f"Sortie — {self.object.patient.nom_complet}"
        ctx['url_retour'] = reverse('hospitalisation_web:hospitalisation_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  DECES — CRUD                                              ║
# ╚════════════════════════════════════════════════════════════╝

class DecesListView(LoginRequiredMixin, ListView):
    model = Deces
    template_name = 'hospitalisation/deces_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_deces',)

    def get_queryset(self):
        qs = Deces.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(cause_directe__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Décès',
            'url_create': 'hospitalisation_web:deces_create',
            'url_update': 'hospitalisation_web:deces_update',
            'url_delete': 'hospitalisation_web:deces_delete',
            'url_detail': 'hospitalisation_web:deces_detail',
            'url_import': 'hospitalisation_web:deces_import',
            'url_export': 'hospitalisation_web:deces_export',
            'breadcrumb': [
                ('Parcours', reverse('hospitalisation_web:accueil')),
                ('Décès', None),
            ],
        })
        return ctx


class DecesCreateView(LoginRequiredMixin, CreateView):
    model = Deces
    form_class = DecesForm
    template_name = 'hospitalisation/deces_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'episode_pk' in self.kwargs:
            initial['episode_atu'] = self.kwargs['episode_pk']
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Décès enregistré.')
        return reverse('hospitalisation_web:deces_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau décès'
        ctx['url_retour'] = reverse('hospitalisation_web:deces_liste')
        return ctx


class DecesUpdateView(LoginRequiredMixin, UpdateView):
    model = Deces
    form_class = DecesForm
    template_name = 'hospitalisation/deces_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Décès modifié.')
        return reverse('hospitalisation_web:deces_detail', kwargs={'pk': self.object.pk})


class DecesDeleteView(LoginRequiredMixin, DeleteView):
    model = Deces
    template_name = 'hospitalisation/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Décès supprimé.')
        return reverse_lazy('hospitalisation_web:deces_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class DecesDetailView(LoginRequiredMixin, DetailView):
    model = Deces
    template_name = 'hospitalisation/deces_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f"Décès — {self.object.patient.nom_complet}"
        ctx['url_retour'] = reverse('hospitalisation_web:deces_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT — CRUD                                  ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientCreateView(LoginRequiredMixin, CreateView):
    model = MouvementPatient
    form_class = MouvementPatientForm
    template_name = 'hospitalisation/mouvement_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        return initial

    def form_valid(self, form):
        form.instance.id_utilisateur = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Mouvement enregistré.')
        return reverse('hospitalisation_web:hospitalisation_detail',
                       kwargs={'pk': self.object.hospitalisation.pk})


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — vues factorisées                        ║
# ╚════════════════════════════════════════════════════════════╝

def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None, fallbacks=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ctx_commun = {
        'titre': titre,
        'url_retour': url_liste_name,
        'colonnes_exemple': [nom for _, nom in colonnes],
        'exemple_ligne': exemple_ligne_pour(modele_label),
        'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
    }
    if request.method == 'POST':
        form = ImportFileForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.cleaned_data['fichier']
            mode = form.cleaned_data['mode']
            try:
                if mode == 'valider':
                    rapport = valider_import(fichier, form_class,
                                             config_fk=config_fk, fallbacks=fallbacks)
                else:
                    rapport = executer_import(fichier, form_class,
                                              config_fk=config_fk, fallbacks=fallbacks)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(
                            request,
                            f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.',
                        )
                return render(request, 'hospitalisation/import.html',
                              {**ctx_commun, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'hospitalisation/import.html', {**ctx_commun, 'form': form})


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all()
            ordre = ORDRE_EXPORT.get(modele_label)
            if ordre:
                qs = qs.order_by(*ordre)
            lignes = exporter_lignes(qs, colonnes)
            noms = [nom for _, nom in colonnes]
            if fmt == 'csv':
                contenu = exporter_csv(lignes, noms)
                resp = HttpResponse(contenu, content_type='text/csv; charset=utf-8-sig')
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.csv"'
            else:
                contenu = exporter_xlsx(lignes, noms)
                resp = HttpResponse(
                    contenu,
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                )
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.xlsx"'
            return resp
    else:
        form = ExportForm()
    return render(request, 'hospitalisation/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


# ─── Wrappers import/export ──────────────────────────────────

@login_required
def hospitalisation_import(request):
    return _vue_import(
        request, modele=Hospitalisation, form_class=HospitalisationImportForm,
        titre='Hospitalisations', url_liste_name='hospitalisation_web:hospitalisation_liste',
        modele_label='Hospitalisation', config_fk=FK_CONFIG['Hospitalisation'],
    )


@login_required
def hospitalisation_export(request):
    return _vue_export(request, modele=Hospitalisation, modele_label='Hospitalisation',
                       prefixe='hospitalisations',
                       url_liste_name='hospitalisation_web:hospitalisation_liste')


@login_required
def deces_import(request):
    return _vue_import(
        request, modele=Deces, form_class=DecesImportForm,
        titre='Décès', url_liste_name='hospitalisation_web:deces_liste',
        modele_label='Deces', config_fk=FK_CONFIG['Deces'],
    )


@login_required
def deces_export(request):
    return _vue_export(request, modele=Deces, modele_label='Deces',
                       prefixe='deces', url_liste_name='hospitalisation_web:deces_liste')


