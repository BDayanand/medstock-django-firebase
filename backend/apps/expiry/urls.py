from django.urls import path
from apps.expiry import views

urlpatterns = [
    path('alerts', views.expiry_alerts, name='expiry-alerts'),
    path('expiring', views.expiring_items, name='expiring-items'),
    path('expired', views.expired_items, name='expired-items'),
    path('wastage/summary', views.wastage_summary, name='wastage-summary'),
    path('wastage', views.wastage_records, name='wastage-records'),
]
