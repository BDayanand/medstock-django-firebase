from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.departments.views import DepartmentViewSet, DepartmentAllocationViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'', DepartmentViewSet, basename='department')
router.register(r'allocations', DepartmentAllocationViewSet, basename='department-allocation')

urlpatterns = router.urls
