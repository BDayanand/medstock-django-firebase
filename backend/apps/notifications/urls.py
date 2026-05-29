from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.notifications.views import NotificationViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'', NotificationViewSet, basename='notification')

urlpatterns = router.urls
