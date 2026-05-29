from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

@api_view(['GET'])
@permission_classes([AllowAny])
def root_index(request):
    """Root API endpoint"""
    return Response({
        'message': 'Medical College Inventory API',
        'health': '/health',
        'apiBase': '/api',
        'docsHint': 'Use /api/* endpoints for app features',
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def api_index(request):
    """API index"""
    return Response({
        'message': 'API is running',
        'endpoints': {
            'auth': '/api/auth',
            'inventory': '/api/inventory',
            'transactions': '/api/transactions',
            'dashboard': '/api/dashboard',
            'notifications': '/api/notifications',
            'suppliers': '/api/suppliers',
            'audit': '/api/audit',
            'expiry': '/api/expiry',
            'departments': '/api/departments',
            'compliance': '/api/compliance',
        }
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint"""
    return Response({'status': 'healthy'})

urlpatterns = [
    path('', root_index, name='root'),
    path('health', health_check, name='health'),
    path('api', api_index, name='api-index'),
    path('api/', api_index, name='api-index-slash'),

    # Auth
    path('api/auth/', include('apps.auth_app.urls')),
    path('api/auth', include('apps.auth_app.urls')),

    # Inventory
    path('api/inventory/', include('apps.inventory.urls')),
    path('api/inventory', include('apps.inventory.urls')),

    # Transactions
    path('api/transactions/', include('apps.transactions.urls')),
    path('api/transactions', include('apps.transactions.urls')),

    # Dashboard
    path('api/dashboard/', include('apps.dashboard.urls')),
    path('api/dashboard', include('apps.dashboard.urls')),

    # Notifications
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/notifications', include('apps.notifications.urls')),

    # Suppliers
    path('api/suppliers/', include('apps.suppliers.urls')),
    path('api/suppliers', include('apps.suppliers.urls')),

    # Audit
    path('api/audit/', include('apps.audit.urls')),
    path('api/audit', include('apps.audit.urls')),

    # Expiry
    path('api/expiry/', include('apps.expiry.urls')),
    path('api/expiry', include('apps.expiry.urls')),

    # Departments
    path('api/departments/', include('apps.departments.urls')),
    path('api/departments', include('apps.departments.urls')),

    # Compliance
    path('api/compliance/', include('apps.compliance.urls')),
    path('api/compliance', include('apps.compliance.urls')),
]
