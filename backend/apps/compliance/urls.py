from django.urls import re_path
from apps.compliance import views

urlpatterns = [
    re_path(r'^standards/?$',     views.get_standards,    name='compliance-standards'),
    re_path(r'^summary/?$',       views.get_summary,      name='compliance-summary'),
    re_path(r'^non-compliant/?$', views.get_non_compliant,name='compliance-non-compliant'),
    re_path(r'^report/?$',        views.get_report,       name='compliance-report'),
    re_path(r'^audit-log/?$',     views.get_audit_log,    name='compliance-audit-log'),
    re_path(r'^items/(?P<item_id>[^/]+)/?$', views.item_compliance, name='compliance-item'),
]
