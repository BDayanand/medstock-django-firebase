from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.transactions.serializers import TransactionSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.core.firestore_services import TransactionService, InventoryService, AuditService, NotificationService


class TransactionViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        transaction_type = request.query_params.get('type')
        status_filter = request.query_params.get('status')

        transactions = TransactionService.get_all(order_by='created_at')

        if transaction_type:
            transactions = [t for t in transactions if t.get('type', '').upper() == transaction_type.upper()]

        if status_filter:
            transactions = [t for t in transactions if t.get('status', '').upper() == status_filter.upper()]

        if request.user.role == 'STAFF':
            filtered = []
            for t in transactions:
                if t.get('requester_uid') == request.user.uid or t.get('processed_by') == request.user.uid:
                    filtered.append(t)
            transactions = filtered

        transactions = transactions[:300]
        serializer = TransactionSerializer(transactions, many=True)
        return Response({'transactions': serializer.data})

    @action(detail=False, methods=['post'], url_path='issue', permission_classes=[IsAdminOrStaff])
    def issue(self, request):
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')
        department = request.data.get('department', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        item = InventoryService.get_by_id(item_id)
        if not item:
            return Response({'error': 'Item not found'}, status=404)

        available = int(item.get('available_quantity', 0))
        if available < quantity:
            return Response({
                'error': f'Insufficient stock. Available: {available}'
            }, status=400)

        new_available = available - quantity
        new_issued = int(item.get('issued_quantity', 0)) + quantity
        is_low_stock = new_available <= int(item.get('minimum_threshold', 10))

        InventoryService.update(item['id'], {
            'available_quantity': new_available,
            'issued_quantity': new_issued,
            'is_low_stock': is_low_stock,
        })

        txn = TransactionService.create({
            'item_id': item['id'],
            'type': 'ISSUE',
            'status': 'COMPLETED',
            'quantity': quantity,
            'requester_uid': request.user.uid,
            'requester_name': request.user.display_name or request.user.email,
            'department': department,
            'notes': notes,
            'processed_by': request.user.uid,
        })

        AuditService.log(request.user.uid, 'ISSUE', 'InventoryItem', item['id'],
                         {'quantity': quantity, 'item_name': item.get('name')})

        serializer = TransactionSerializer(txn)
        return Response({'transaction': serializer.data}, status=201)

    @action(detail=False, methods=['post'], url_path='return', permission_classes=[IsAdminOrStaff])
    def return_items(self, request):
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        item = InventoryService.get_by_id(item_id)
        if not item:
            return Response({'error': 'Item not found'}, status=404)

        issued = int(item.get('issued_quantity', 0))
        if issued < quantity:
            return Response({
                'error': f'Cannot return more than issued. Issued: {issued}'
            }, status=400)

        new_available = int(item.get('available_quantity', 0)) + quantity
        new_issued = issued - quantity
        is_low_stock = new_available <= int(item.get('minimum_threshold', 10))

        InventoryService.update(item['id'], {
            'available_quantity': new_available,
            'issued_quantity': new_issued,
            'is_low_stock': is_low_stock,
        })

        txn = TransactionService.create({
            'item_id': item['id'],
            'type': 'RETURN',
            'status': 'COMPLETED',
            'quantity': quantity,
            'requester_uid': request.user.uid,
            'requester_name': request.user.display_name or request.user.email,
            'notes': notes,
            'processed_by': request.user.uid,
        })

        AuditService.log(request.user.uid, 'RETURN', 'InventoryItem', item['id'],
                         {'quantity': quantity, 'item_name': item.get('name')})

        serializer = TransactionSerializer(txn)
        return Response({'transaction': serializer.data}, status=201)

    @action(detail=False, methods=['post'], url_path='restock', permission_classes=[IsAdmin])
    def restock(self, request):
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        item = InventoryService.get_by_id(item_id)
        if not item:
            return Response({'error': 'Item not found'}, status=404)

        new_total = int(item.get('total_quantity', 0)) + quantity
        new_available = int(item.get('available_quantity', 0)) + quantity
        is_low_stock = new_available <= int(item.get('minimum_threshold', 10))

        InventoryService.update(item['id'], {
            'total_quantity': new_total,
            'available_quantity': new_available,
            'is_low_stock': is_low_stock,
        })

        if is_low_stock:
            try:
                NotificationService.create({
                    'user_uid': 'system',
                    'type': 'LOW_STOCK',
                    'title': f'Low Stock: {item.get("name")}',
                    'message': f'{item.get("name")} still has only {new_available} units (min: {item.get("minimum_threshold", 10)})',
                    'item_id': item['id'],
                    'is_read': False,
                })
            except Exception:
                pass

        txn = TransactionService.create({
            'item_id': item['id'],
            'type': 'RESTOCK',
            'status': 'COMPLETED',
            'quantity': quantity,
            'requester_uid': request.user.uid,
            'requester_name': request.user.display_name or request.user.email,
            'notes': notes,
            'processed_by': request.user.uid,
        })

        AuditService.log(request.user.uid, 'CREATE', 'InventoryItem', item['id'],
                         {'action': 'restock', 'quantity': quantity, 'item_name': item.get('name')})

        serializer = TransactionSerializer(txn)
        return Response({
            'transaction': serializer.data,
            'item': {
                '_id': item['id'],
                'name': item.get('name'),
                'availableQuantity': new_available,
                'totalQuantity': new_total,
                'isLowStock': is_low_stock,
            }
        }, status=201)
