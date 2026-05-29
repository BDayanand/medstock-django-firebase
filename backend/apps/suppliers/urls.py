from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.suppliers.views import SupplierViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'', SupplierViewSet, basename='supplier')

urlpatterns = router.urls
