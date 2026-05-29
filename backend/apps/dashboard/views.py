from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrStaff
from apps.core.firestore_services import InventoryService, TransactionService
from collections import defaultdict
from datetime import datetime, timezone, timedelta


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def metrics(request):
    items = InventoryService.get_all()
    total_items = len(items)
    total_units = sum(int(i.get('total_quantity', 0)) for i in items)
    available_units = sum(int(i.get('available_quantity', 0)) for i in items)
    issued_units = sum(int(i.get('issued_quantity', 0)) for i in items)
    low_stock_count = sum(1 for i in items if i.get('is_low_stock'))

    return Response({'metrics': {
        'totalItems': total_items,
        'totalUnits': total_units,
        'availableUnits': available_units,
        'issuedUnits': issued_units,
        'lowStockCount': low_stock_count,
    }})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def category_breakdown(request):
    items = InventoryService.get_all()
    breakdown = defaultdict(lambda: {'totalUnits': 0, 'availableUnits': 0, 'count': 0})
    for i in items:
        cat = i.get('category', 'Unknown')
        breakdown[cat]['totalUnits'] += int(i.get('total_quantity', 0))
        breakdown[cat]['availableUnits'] += int(i.get('available_quantity', 0))
        breakdown[cat]['count'] += 1
    result = [
        {'category': cat, **data}
        for cat, data in sorted(breakdown.items(), key=lambda x: -x[1]['availableUnits'])
    ]
    return Response({'categories': result})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def monthly_usage(request):
    now = datetime.now(timezone.utc)
    six_months_ago = now - timedelta(days=180)
    transactions = TransactionService.get_all()

    monthly_data = defaultdict(int)
    for t in transactions:
        if t.get('type') != 'ISSUE':
            continue
        created = t.get('created_at', '')
        if not created:
            continue
        try:
            dt = datetime.fromisoformat(created)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            continue
        if dt < six_months_ago:
            continue
        label = dt.strftime('%b %Y')
        monthly_data[label] += int(t.get('quantity', 0))

    usage = []
    for i in range(5, -1, -1):
        month_date = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        label = month_date.strftime('%b %Y')
        usage.append({'period': label, 'quantityIssued': monthly_data.get(label, 0)})

    return Response({'usage': usage})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def low_stock_items(request):
    from apps.inventory.serializers import InventoryItemSerializer
    items = InventoryService.get_all()
    low_stock = [i for i in items if i.get('is_low_stock')]
    low_stock.sort(key=lambda x: int(x.get('available_quantity', 0)))
    serializer = InventoryItemSerializer(low_stock, many=True)
    return Response({'items': serializer.data})
