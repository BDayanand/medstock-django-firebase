from django.urls import path
from apps.dashboard import views

urlpatterns = [
    path('metrics', views.metrics, name='metrics'),
    path('category-breakdown', views.category_breakdown, name='category-breakdown'),
    path('monthly-usage', views.monthly_usage, name='monthly-usage'),
    path('low-stock', views.low_stock_items, name='low-stock'),
]
