from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdmin
from apps.core.firestore_services import AuditService
from apps.audit.serializers import AuditLogSerializer


@api_view(['GET'])
@permission_classes([IsAdmin])
def audit_logs(request):
    limit = int(request.query_params.get('limit', 100))
    logs = AuditService.get_all(order_by='created_at', limit=limit)
    serializer = AuditLogSerializer(logs, many=True)
    return Response({'logs': serializer.data})
