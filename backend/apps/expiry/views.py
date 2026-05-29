from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrStaff, IsAdmin
from apps.core.firestore_services import InventoryService, ExpiryService
from datetime import datetime, timezone, timedelta


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expiry_alerts(request):
    now = datetime.now(timezone.utc).date().isoformat()
    in_7 = (datetime.now(timezone.utc).date() + timedelta(days=7)).isoformat()
    in_30 = (datetime.now(timezone.utc).date() + timedelta(days=30)).isoformat()

    items = InventoryService.get_all()

    expired_count = 0
    expiring_7 = 0
    expiring_30 = 0

    for item in items:
        expiry = item.get('expiry_date')
        if not expiry:
            continue
        avail = int(item.get('available_quantity', 0))
        if avail <= 0:
            continue
        if expiry < now:
            expired_count += 1
        elif expiry <= in_7:
            expiring_7 += 1
        elif expiry <= in_30:
            expiring_30 += 1

    return Response({
        'expired': expired_count,
        'expiringWithin7Days': expiring_7,
        'expiringWithin30Days': expiring_30,
    })


def _serialize_item(item):
    return {
        '_id': item.get('id', ''),
        'itemCode': item.get('item_code', ''),
        'name': item.get('name', ''),
        'expiryDate': item.get('expiry_date'),
        'availableQuantity': int(item.get('available_quantity', 0)),
        'category': item.get('category', ''),
        'location': item.get('location', ''),
    }


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expiring_items(request):
    try:
        days = int(request.query_params.get('days', 30))
        if days < 1:
            days = 30
    except (ValueError, TypeError):
        return Response({'error': 'days must be a positive integer'}, status=400)

    now = datetime.now(timezone.utc).date().isoformat()
    cutoff = (datetime.now(timezone.utc).date() + timedelta(days=days)).isoformat()

    items = InventoryService.get_expiring(now, cutoff)
    return Response({
        'items': [_serialize_item(i) for i in items],
        'count': len(items),
    })


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expired_items(request):
    now = datetime.now(timezone.utc).date().isoformat()
    items = InventoryService.get_expired(now)
    return Response({
        'items': [_serialize_item(i) for i in items],
        'count': len(items),
    })


@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrStaff])
def wastage_records(request):
    if request.method == 'GET':
        records = ExpiryService.get_all(order_by='created_at')
        item_id = request.query_params.get('itemId')
        if item_id:
            records = [r for r in records if r.get('item_id') == item_id]

        data = []
        for r in records:
            item_name = ''
            item = InventoryService.get_by_id(r.get('item_id', ''))
            if item:
                item_name = item.get('name', r.get('item_code', ''))
            else:
                item_name = r.get('item_code', '')

            data.append({
                '_id': r.get('id', ''),
                'itemCode': r.get('item_code', ''),
                'itemName': item_name,
                'quantity': r.get('quantity', 0),
                'reason': r.get('reason', ''),
                'recordedBy': r.get('recorded_by', ''),
                'createdAt': r.get('created_at', ''),
            })

        return Response({'records': data})

    item_id = request.data.get('itemId', '')
    quantity = int(request.data.get('quantity', 0))
    reason = request.data.get('reason', 'Unknown')

    if not item_id or quantity <= 0:
        return Response({'error': 'itemId and quantity are required'}, status=400)

    item_code = ''
    item = InventoryService.get_by_id(item_id)
    if not item:
        return Response({'error': 'Item not found'}, status=404)

    item_code = item.get('item_code', '')
    available = int(item.get('available_quantity', 0))
    if available < quantity:
        return Response({'error': 'Insufficient available quantity'}, status=400)

    InventoryService.update(item['id'], {
        'available_quantity': available - quantity,
    })

    record = ExpiryService.create({
        'item_id': item_id,
        'item_code': item_code,
        'quantity': quantity,
        'reason': reason,
        'recorded_by': getattr(request.user, 'uid', 'system'),
    })

    return Response({
        'record': {
            '_id': record.get('id', ''),
            'itemCode': record.get('item_code', ''),
            'quantity': record.get('quantity', 0),
            'reason': record.get('reason', ''),
            'createdAt': record.get('created_at', ''),
        }
    }, status=201)


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def wastage_summary(request):
    records = ExpiryService.get_all()
    summary = {}
    for r in records:
        reason = r.get('reason', 'Unknown')
        if reason not in summary:
            summary[reason] = {'totalQuantity': 0, 'count': 0}
        summary[reason]['totalQuantity'] += int(r.get('quantity', 0))
        summary[reason]['count'] += 1

    data = [
        {'_id': reason, **vals}
        for reason, vals in sorted(summary.items(), key=lambda x: -x[1]['totalQuantity'])
    ]
    return Response({'summary': data})
