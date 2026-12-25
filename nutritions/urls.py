from rest_framework.routers import DefaultRouter
from .views import (
    AllaitementViewSet, AlimentationViewSet,
)

router = DefaultRouter()
router.register('allaitements', AllaitementViewSet, basename='allaitement')
router.register('alimentations', AlimentationViewSet, basename='alimentation')

urlpatterns = router.urls

