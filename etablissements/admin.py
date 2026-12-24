from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import (
    Hopital, Service, Chambre, Materiel, Unite, Lit,
    StatutLit, Module, Action,
)


@admin.register(Hopital)
class HopitalAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'telephone', 'is_deleted')
    search_fields = ('code', 'nom')


@admin.register(Service)
class ServiceAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'hopital', 'is_deleted')
    list_filter = ('hopital',)
    search_fields = ('code', 'nom')


@admin.register(Chambre)
class ChambreAdmin(BaseModelAdmin):
    list_display = ('numero', 'service', 'etage', 'capacite', 'is_deleted')
    list_filter = ('service__hopital', 'service')
    search_fields = ('numero',)


@admin.register(Materiel)
class MaterielAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'quantite', 'is_deleted')
    search_fields = ('code', 'nom')
    
    
@admin.register(Unite)
class UniteAdmin(BaseModelAdmin):
    list_display = ('service', 'nom', 'code', 'description',  'is_deleted')
    list_filter = ('nom', 'code')
    

@admin.register(StatutLit)
class StatutLitAdmin(BaseModelAdmin):
    list_display = ('code', 'libelle', 'statut', 'is_deleted')
    list_filter = ('statut',)
    
    
@admin.register(Lit)
class LitAdmin(BaseModelAdmin):
    list_display = ('service', 'chambre', 'nom', 'statut', 'is_deleted')
    list_filter = ('nom',)


@admin.register(Module)
class ModuleAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'actif', 'is_deleted')
    list_filter = ('actif',)
    search_fields = ('code', 'nom')


@admin.register(Action)
class ActionAdmin(BaseModelAdmin):
    list_display = ('code', 'nom', 'is_deleted')
    search_fields = ('code', 'nom')

