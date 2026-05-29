from django.urls import path
from rest_framework.routers import DefaultRouter
from apps.auth_app.views import UserViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('sync', UserViewSet.as_view({'post': 'sync'}), name='sync-user'),
    path('me', UserViewSet.as_view({'get': 'me'}), name='get-me'),
    path('users', UserViewSet.as_view({'get': 'list_users'}), name='list-users'),
    path('users/<str:uid>/role', UserViewSet.as_view({'patch': 'update_role'}), name='update-user-role'),
] + router.urls
