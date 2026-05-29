from django.urls import re_path
from rest_framework.routers import DefaultRouter
from apps.inventory.views import InventoryViewSet, export_csv_view, export_pdf_view

router = DefaultRouter(trailing_slash=False)
router.register(r'', InventoryViewSet, basename='inventory')

# Explicit routes that accept both /path and /path/ (trailing slash optional)
urlpatterns = router.urls + [
    re_path(r'^export/csv/?$',              export_csv_view,                                        name='inventory-export-csv'),
    re_path(r'^export/pdf/?$',              export_pdf_view,                                        name='inventory-export-pdf'),
    re_path(r'^expiring/?$',                InventoryViewSet.as_view({'get': 'expiring'}),           name='inventory-expiring'),
    re_path(r'^code/(?P<code>[^/]+)/?$',    InventoryViewSet.as_view({'get': 'by_code'}),           name='inventory-by-code'),
]
