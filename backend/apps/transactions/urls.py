from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.transactions.views import TransactionViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'', TransactionViewSet, basename='transaction')

urlpatterns = router.urls
