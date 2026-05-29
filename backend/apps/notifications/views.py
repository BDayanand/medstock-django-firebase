from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from apps.notifications.serializers import NotificationSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.core.firestore_services import NotificationService, InventoryService


class NotificationViewSet(viewsets.ViewSet):
    permission_classes = [IsAdminOrStaff]

    def list(self, request, *args, **kwargs):
        notifications = NotificationService.get_all(order_by='created_at')
        serializer = NotificationSerializer(notifications, many=True)
        return Response({'notifications': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        notification = NotificationService.get_by_id(kwargs.get('pk'))
        if not notification:
            return Response({'error': 'Notification not found'}, status=404)
        serializer = NotificationSerializer(notification)
        return Response({'notification': serializer.data})

    @action(detail=True, methods=['patch'], url_path='read')
    def mark_read(self, request, pk=None):
        notification = NotificationService.get_by_id(pk)
        if not notification:
            return Response({'error': 'Notification not found'}, status=404)
        NotificationService.update(pk, {'is_read': True})
        notification['is_read'] = True
        serializer = NotificationSerializer(notification)
        return Response({'notification': serializer.data})

    @action(detail=False, methods=['post'], url_path='generate-low-stock', permission_classes=[IsAdmin])
    def generate_low_stock(self, request):
        from django.conf import settings
        threshold = getattr(settings, 'LOW_STOCK_DEFAULT_THRESHOLD', 10)

        items = InventoryService.get_all()
        low_stock_items = [i for i in items if int(i.get('available_quantity', 0)) <= int(i.get('minimum_threshold', threshold))]

        created = []
        for item in low_stock_items:
            notification = NotificationService.create({
                'user_uid': 'system',
                'type': 'LOW_STOCK',
                'title': f'Low Stock: {item.get("name")}',
                'message': f'{item.get("name")} has only {item.get("available_quantity")} units remaining (threshold: {threshold}).',
                'item_id': item.get('id', ''),
                'is_read': False,
            })
            created.append(notification)

        serializer = NotificationSerializer(created, many=True)
        return Response({'notifications': serializer.data, 'message': f'{len(created)} alerts generated'})
