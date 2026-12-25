from django.contrib import admin

from core.admin import BaseModelAdmin
from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


@admin.register(Allaitement)
class AllaitementAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'type_allaitement', 'age_allaitement_maternel_exclusif',
        'age_diversification', 'age_sevrage', 'is_deleted',
    )
    list_filter = ('type_allaitement',)
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')


@admin.register(Alimentation)
class AlimentationAdmin(BaseModelAdmin):
    list_display = (
        'patient', 'type_alimentation', 'conclusion', 'appetit',
        'frequence', 'is_deleted',
    )
    list_filter = ('conclusion', 'appetit', 'frequence')
    search_fields = ('patient__numero_patient', 'patient__nom', 'patient__prenom')
    autocomplete_fields = ('patient',)
    readonly_fields = ('is_deleted', 'deleted_at', 'created_at', 'updated_at')

