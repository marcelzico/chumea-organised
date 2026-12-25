from rest_framework.routers import DefaultRouter
from .views import (
    VaccinationPevViewSet, VaccinationHorsPevViewSet,
)

router = DefaultRouter()
router.register('vaccinations-pev', VaccinationPevViewSet, basename='vaccination-pev')
router.register('vaccinations-hors-pev', VaccinationHorsPevViewSet, basename='vaccination-hors-pev')

urlpatterns = router.urls

