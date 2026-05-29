from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrStaff, IsAdmin
from apps.core.firestore_services import ComplianceService, InventoryService

COMPLIANCE_STANDARDS = [
    'ISO 13485', 'FDA 21 CFR', 'CE Marking', 'WHO GMP',
    'ISO 9001', 'NABH', 'JCI', 'CDSCO',
]


def _has_compliance(item):
    cs = item.get('compliance_standards')
    if cs is None:
        return False
    if isinstance(cs, list):
        return len(cs) > 0
    return bool(cs)


def _item_has_standard(item, standard):
    cs = item.get('compliance_standards', [])
    if isinstance(cs, list):
        return standard in cs
    return False


def _serialize_item(item):
    return {
        '_id': item.get('id', ''),
        'itemCode': item.get('item_code', ''),
        'name': item.get('name', ''),
        'category': item.get('category', ''),
        'manufacturer': item.get('manufacturer', ''),
        'complianceStandards': item.get('compliance_standards', []),
    }


def _serialize_log(record, item_code=''):
    return {
        '_id': record.get('id', ''),
        'itemCode': item_code,
        'standards': record.get('standards', []),
        'details': record.get('details', ''),
        'recordedBy': record.get('recorded_by', ''),
        'createdAt': record.get('created_at', ''),
    }


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_standards(request):
    return Response({'standards': COMPLIANCE_STANDARDS})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_summary(request):
    all_items = InventoryService.get_all()
    total = len(all_items)
    compliant = [i for i in all_items if _has_compliance(i)]
    compliant_count = len(compliant)
    percentage = round((compliant_count / total * 100), 1) if total > 0 else 0

    breakdown = []
    for standard in COMPLIANCE_STANDARDS:
        count = sum(1 for i in all_items if _item_has_standard(i, standard))
        if count > 0:
            breakdown.append({'_id': standard, 'count': count})

    return Response({
        'totalItems': total,
        'compliantItems': compliant_count,
        'compliancePercentage': percentage,
        'standardsBreakdown': breakdown,
    })


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_non_compliant(request):
    all_items = InventoryService.get_all()
    non_compliant = [i for i in all_items if not _has_compliance(i)]
    return Response({'items': [_serialize_item(i) for i in non_compliant]})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_report(request):
    standard = request.query_params.get('standard', '')
    all_items = InventoryService.get_all()

    if standard:
        filtered = [i for i in all_items if _item_has_standard(i, standard)]
    else:
        filtered = [i for i in all_items if _has_compliance(i)]

    return Response({'items': [_serialize_item(i) for i in filtered]})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_audit_log(request):
    records = ComplianceService.get_all(order_by='created_at')
    items = InventoryService.get_all()
    item_map = {i.get('id', ''): i.get('item_code', '') for i in items}

    data = [
        _serialize_log(record, item_map.get(record.get('item_id', ''), record.get('item_id', '')))
        for record in records
    ]
    return Response({'logs': data})


@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrStaff])
def item_compliance(request, item_id):
    item = InventoryService.get_by_id(item_id)
    if not item:
        return Response({'error': 'Item not found'}, status=404)

    if request.method == 'GET':
        return Response({
            'item': _serialize_item(item),
            'standards': item.get('compliance_standards', []),
        })

    standards = request.data.get('standards', [])
    if isinstance(standards, str):
        standards = [standards]
    elif not isinstance(standards, list):
        standards = []

    details = request.data.get('details', '')

    if not standards:
        return Response({'error': 'standards list is required'}, status=400)

    existing = item.get('compliance_standards', [])
    if not isinstance(existing, list):
        existing = []
    updated = list(set(existing + standards))

    InventoryService.update(item['id'], {
        'compliance_standards': updated,
    })

    record = ComplianceService.create({
        'item_id': item['id'],
        'standards': standards,
        'details': details,
        'recorded_by': getattr(request.user, 'uid', 'system'),
    })

    updated_item = InventoryService.get_by_id(item['id'])

    return Response({
        'item': _serialize_item(updated_item),
        'record': _serialize_log(record, updated_item.get('item_code', '')),
    }, status=201)
