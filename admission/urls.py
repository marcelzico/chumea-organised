"""
URLs API DRF — admission.
Préfixe : /api/admission/

Endpoints :
- /api/admission/episodes/                       (CRUD + POST /<id>/clore/)
- /api/admission/admissions/                     (CRUD + POST /<id>/valider/)
"""
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('episodes', views.EpisodeATUViewSet, basename='episode-atu')
router.register('admissions', views.AdmissionViewSet, basename='admission')


urlpatterns = router.urls