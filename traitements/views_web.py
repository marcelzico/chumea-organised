"""
Vues web M11 — traitements (contexte global).

Stratégie :
- 7 CRUD principaux (PrescriptionExamenConsultation, PrescriptionExamenAdmission,
  PrescriptionTraitement, TraitementItemTemplate, Protocole, TraitementItemInstance,
  SuiviTraitement)
- Les items d'examen et items de traitement sont gérés en inline dans le parent
  (via formset dans le formulaire)
- Les résultats d'examen sont édités via une vue dédiée
- SuiviTraitement a une page dédiée (liste + update)
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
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
    PrescriptionTraitementForm, ProtocoleForm, ProtocoleItemFormSet,
    SuiviTraitementForm, TraitementItemInstanceForm, TraitementItemInstanceFormSet,
    TraitementItemTemplateForm,
    ImportFileForm, ExportForm,
    TraitementItemTemplateImportForm, ProtocoleImportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from .models import (
    PrescriptionTraitement, Protocole, SuiviTraitement,
    TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'traitements/accueil.html', {
        'titre': 'traitements',
        'breadcrumb': [('traitements', None)],
        'stats': {
            'prescriptions_traitement': PrescriptionTraitement.objects.count(),
            'templates': TraitementItemTemplate.objects.count(),
            'protocoles': Protocole.objects.count(),
            'suivis': SuiviTraitement.objects.count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT — CRUD                            ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementListView(LoginRequiredMixin, ListView):
    model = PrescriptionTraitement
    template_name = 'traitements/prescription_traitement_liste.html'
    paginate_by = 25
    ordering = ('-date_heure',)

    def get_queryset(self):
        qs = PrescriptionTraitement.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Prescriptions de traitement',
            'url_create': 'traitements_web:pt_create',
            'url_update': 'traitements_web:pt_update',
            'url_delete': 'traitements_web:pt_delete',
            'url_detail': 'traitements_web:pt_detail',
            'breadcrumb': [('traitements', reverse('traitements_web:accueil')),
                           ('Traitements', None)],
        })
        return ctx


class PrescriptionTraitementCreateView(LoginRequiredMixin, CreateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementForm
    template_name = 'traitements/prescription_traitement_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle prescription de traitement'
        ctx['url_retour'] = reverse('traitements_web:pt_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('traitements_web:pt_detail', kwargs={'pk': self.object.pk})


class PrescriptionTraitementUpdateView(LoginRequiredMixin, UpdateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementForm
    template_name = 'traitements/prescription_traitement_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('traitements_web:pt_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('traitements_web:pt_detail', kwargs={'pk': self.object.pk})


class PrescriptionTraitementDeleteView(LoginRequiredMixin, DeleteView):
    model = PrescriptionTraitement
    template_name = 'traitements/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse_lazy('traitements_web:pt_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionTraitementDetailView(LoginRequiredMixin, DetailView):
    model = PrescriptionTraitement
    template_name = 'traitements/prescription_traitement_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('traitements_web:pt_liste')
        ctx['items'] = self.object.items.select_related().order_by('nom')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT TEMPLATE — CRUD (bibliothèque)                 ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplateListView(LoginRequiredMixin, ListView):
    model = TraitementItemTemplate
    template_name = 'traitements/traitement_template_liste.html'
    paginate_by = 25
    ordering = ('categorie', 'nom', '-version')

    def get_queryset(self):
        qs = TraitementItemTemplate.objects.all()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nom__icontains=q) | Q(dosage__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Templates de traitement',
            'url_create': 'traitements_web:tt_create',
            'url_update': 'traitements_web:tt_update',
            'url_delete': 'traitements_web:tt_delete',
            'url_detail': 'traitements_web:tt_detail',
            'url_import': 'traitements_web:tt_import',
            'url_export': 'traitements_web:tt_export',
            'breadcrumb': [('traitements', reverse('traitements_web:accueil')),
                           ('Templates', None)],
        })
        return ctx


class TraitementItemTemplateCreateView(LoginRequiredMixin, CreateView):
    model = TraitementItemTemplate
    form_class = TraitementItemTemplateForm
    template_name = 'traitements/traitement_template_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Template créé.')
        return reverse_lazy('traitements_web:tt_liste')


class TraitementItemTemplateUpdateView(LoginRequiredMixin, UpdateView):
    model = TraitementItemTemplate
    form_class = TraitementItemTemplateForm
    template_name = 'traitements/traitement_template_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Template modifié.')
        return reverse_lazy('traitements_web:tt_liste')


class TraitementItemTemplateDeleteView(LoginRequiredMixin, DeleteView):
    model = TraitementItemTemplate
    template_name = 'traitements/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Template supprimé.')
        return reverse_lazy('traitements_web:tt_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class TraitementItemTemplateDetailView(LoginRequiredMixin, DetailView):
    model = TraitementItemTemplate
    template_name = 'traitements/traitement_template_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('traitements_web:tt_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  PROTOCOLE — CRUD                                          ║
# ╚════════════════════════════════════════════════════════════╝

class ProtocoleListView(LoginRequiredMixin, ListView):
    model = Protocole
    template_name = 'traitements/protocole_liste.html'
    paginate_by = 25
    ordering = ('categorie', 'nom')

    def get_queryset(self):
        qs = Protocole.objects.all()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nom__icontains=q) | Q(description__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Protocoles',
            'url_create': 'traitements_web:protocole_create',
            'url_update': 'traitements_web:protocole_update',
            'url_delete': 'traitements_web:protocole_delete',
            'url_detail': 'traitements_web:protocole_detail',
            'url_import': 'traitements_web:protocole_import',
            'url_export': 'traitements_web:protocole_export',
            'breadcrumb': [('traitements', reverse('traitements_web:accueil')),
                           ('Protocoles', None)],
        })
        return ctx


class ProtocoleCreateView(LoginRequiredMixin, CreateView):
    model = Protocole
    form_class = ProtocoleForm
    template_name = 'traitements/protocole_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau protocole'
        ctx['url_retour'] = reverse('traitements_web:protocole_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = ProtocoleItemFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ProtocoleItemFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Protocole créé.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('traitements_web:protocole_detail', kwargs={'pk': self.object.pk})


class ProtocoleUpdateView(LoginRequiredMixin, UpdateView):
    model = Protocole
    form_class = ProtocoleForm
    template_name = 'traitements/protocole_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('traitements_web:protocole_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ProtocoleItemFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Protocole modifié.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('traitements_web:protocole_detail', kwargs={'pk': self.object.pk})


class ProtocoleDeleteView(LoginRequiredMixin, DeleteView):
    model = Protocole
    template_name = 'traitements/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Protocole supprimé.')
        return reverse_lazy('traitements_web:protocole_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class ProtocoleDetailView(LoginRequiredMixin, DetailView):
    model = Protocole
    template_name = 'traitements/protocole_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('traitements_web:protocole_liste')
        ctx['items'] = self.object.items.select_related('template').order_by('ordre')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI DE TRAITEMENT — page dédiée                         ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementListView(LoginRequiredMixin, ListView):
    model = SuiviTraitement
    template_name = 'traitements/suivi_traitement_liste.html'
    paginate_by = 50
    ordering = ('-date_heure_prevue',)

    def get_queryset(self):
        qs = SuiviTraitement.objects.select_related('item_instance__prescription__patient')
        item_id = self.request.GET.get('item')
        if item_id:
            qs = qs.filter(item_instance_id=item_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Suivi de traitement',
            'url_retour': reverse('traitements_web:accueil'),
            'url_update': 'traitements_web:suivi_update',
            'url_create': 'traitements_web:suivi_create',
            'breadcrumb': [('traitements', reverse('traitements_web:accueil')),
                           ('Suivi', None)],
        })
        return ctx


class SuiviTraitementCreateView(LoginRequiredMixin, CreateView):
    model = SuiviTraitement
    form_class = SuiviTraitementForm
    template_name = 'traitements/suivi_traitement_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'item_pk' in self.kwargs:
            initial['item_instance'] = self.kwargs['item_pk']
        return initial

    def form_valid(self, form):
        form.instance.id_professionnel = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Suivi enregistré.')
        return reverse('traitements_web:suivi_liste')


class SuiviTraitementUpdateView(LoginRequiredMixin, UpdateView):
    model = SuiviTraitement
    form_class = SuiviTraitementForm
    template_name = 'traitements/suivi_traitement_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi mis à jour.')
        return reverse('traitements_web:suivi_liste')


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT                                           ║
# ╚════════════════════════════════════════════════════════════╝

def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ctx = {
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
                    rapport = valider_import(fichier, form_class, config_fk=config_fk)
                else:
                    rapport = executer_import(fichier, form_class, config_fk=config_fk)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.')
                return render(request, 'traitements/import.html', {**ctx, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'traitements/import.html', {**ctx, 'form': form})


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
    return render(request, 'traitements/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def tt_import(request):
    return _vue_import(request, modele=TraitementItemTemplate,
                       form_class=TraitementItemTemplateImportForm,
                       titre='Templates de traitement',
                       url_liste_name='traitements_web:tt_liste',
                       modele_label='TraitementItemTemplate',
                       config_fk=FK_CONFIG['TraitementItemTemplate'])


@login_required
def tt_export(request):
    return _vue_export(request, modele=TraitementItemTemplate,
                       modele_label='TraitementItemTemplate',
                       prefixe='tt', url_liste_name='traitements_web:tt_liste')


@login_required
def protocole_import(request):
    return _vue_import(request, modele=Protocole,
                       form_class=ProtocoleImportForm,
                       titre='Protocoles',
                       url_liste_name='traitements_web:protocole_liste',
                       modele_label='Protocole',
                       config_fk=FK_CONFIG['Protocole'])


@login_required
def protocole_export(request):
    return _vue_export(request, modele=Protocole,
                       modele_label='Protocole',
                       prefixe='protocoles',
                       url_liste_name='traitements_web:protocole_liste')


