from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.departments.serializers import DepartmentSerializer, DepartmentAllocationSerializer, DepartmentConsumptionSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.core.firestore_services import InventoryService, DepartmentService, DepartmentAllocationService, DepartmentConsumptionService


class DepartmentViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'allocate']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        departments = DepartmentService.get_all(order_by='name')
        serializer = DepartmentSerializer(departments, many=True)
        return Response({'departments': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        department = DepartmentService.get_by_id(kwargs.get('pk'))
        if not department:
            return Response({'error': 'Department not found'}, status=404)
        serializer = DepartmentSerializer(department)
        return Response({'department': serializer.data})

    def create(self, request, *args, **kwargs):
        data = request.data
        mapped = {
            'name': data.get('name', ''),
            'description': data.get('description', ''),
            'contact_info': data.get('contact_info', ''),
        }
        department = DepartmentService.create(mapped)
        serializer = DepartmentSerializer(department)
        return Response({'department': serializer.data}, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        instance = DepartmentService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Department not found'}, status=404)
        data = request.data
        mapped = {
            'name': data.get('name', instance.get('name')),
            'description': data.get('description', instance.get('description', '')),
            'contact_info': data.get('contact_info', instance.get('contact_info', '')),
        }
        DepartmentService.update(instance['id'], mapped)
        updated_instance = DepartmentService.get_by_id(instance['id'])
        serializer = DepartmentSerializer(updated_instance)
        return Response({'department': serializer.data})

    def destroy(self, request, *args, **kwargs):
        instance = DepartmentService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Department not found'}, status=404)
        DepartmentService.delete(instance['id'])
        return Response({'message': 'Department deleted successfully'})

    @action(detail=True, methods=['post'])
    def allocate(self, request, pk=None):
        department = DepartmentService.get_by_id(pk)
        if not department:
            return Response({'error': 'Department not found'}, status=status.HTTP_404_NOT_FOUND)
        item_id = request.data.get('itemId')
        quantity = int(request.data.get('quantity', 0))

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=status.HTTP_400_BAD_REQUEST)

        item = InventoryService.get_by_id(item_id)
        if not item:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)

        available = int(item.get('available_quantity', 0))
        if available < quantity:
            return Response({'error': 'Insufficient stock in main inventory'}, status=status.HTTP_400_BAD_REQUEST)

        InventoryService.update(item['id'], {
            'available_quantity': available - quantity,
            'issued_quantity': int(item.get('issued_quantity', 0)) + quantity,
        })

        existing = DepartmentAllocationService.filter_multi([
            ('department_id', department['id']),
            ('item_id', item['id']),
        ])
        if existing:
            allocation = existing[0]
            new_allocated = int(allocation.get('allocated_quantity', 0)) + quantity
            new_remaining = int(allocation.get('remaining_quantity', 0)) + quantity
            DepartmentAllocationService.update(allocation['id'], {
                'allocated_quantity': new_allocated,
                'remaining_quantity': new_remaining,
            })
        else:
            DepartmentAllocationService.create({
                'department_id': department['id'],
                'item_id': item['id'],
                'allocated_quantity': quantity,
                'used_quantity': 0,
                'remaining_quantity': quantity,
                'allocated_by': request.user.uid,
            })

        return Response({'message': 'Items allocated successfully'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def allocations(self, request, pk=None):
        department = DepartmentService.get_by_id(pk)
        if not department:
            return Response({'error': 'Department not found'}, status=404)
        allocations = DepartmentAllocationService.filter('department_id', department['id'])
        serializer = DepartmentAllocationSerializer(allocations, many=True)
        return Response({'allocations': serializer.data})

    @action(detail=True, methods=['get'])
    def consumption(self, request, pk=None):
        department = DepartmentService.get_by_id(pk)
        if not department:
            return Response({'error': 'Department not found'}, status=404)
        consumption = DepartmentConsumptionService.filter('department_id', department['id'])
        serializer = DepartmentConsumptionSerializer(consumption, many=True)
        return Response({'consumption': serializer.data})


class DepartmentAllocationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        allocations = DepartmentAllocationService.get_all(order_by='created_at')
        serializer = DepartmentAllocationSerializer(allocations, many=True)
        return Response({'allocations': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        allocation = DepartmentAllocationService.get_by_id(kwargs.get('pk'))
        if not allocation:
            return Response({'error': 'Allocation not found'}, status=404)
        serializer = DepartmentAllocationSerializer(allocation)
        return Response({'allocation': serializer.data})

    def update(self, request, *args, **kwargs):
        instance = DepartmentAllocationService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Allocation not found'}, status=404)
        data = request.data
        mapped = {
            'allocated_quantity': int(data.get('allocatedQuantity', data.get('allocated_quantity', instance.get('allocated_quantity', 0)))),
            'used_quantity': int(data.get('usedQuantity', data.get('used_quantity', instance.get('used_quantity', 0)))),
            'remaining_quantity': int(data.get('remainingQuantity', data.get('remaining_quantity', instance.get('remaining_quantity', 0)))),
        }
        DepartmentAllocationService.update(instance['id'], mapped)
        updated_instance = DepartmentAllocationService.get_by_id(instance['id'])
        serializer = DepartmentAllocationSerializer(updated_instance)
        return Response({'allocation': serializer.data})

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def usage(self, request, pk=None):
        allocation = DepartmentAllocationService.get_by_id(pk)
        if not allocation:
            return Response({'error': 'Allocation not found'}, status=404)
        used_quantity = int(request.data.get('usedQuantity', 0))

        if used_quantity <= 0:
            return Response({'error': 'usedQuantity must be positive'}, status=status.HTTP_400_BAD_REQUEST)

        remaining = int(allocation.get('remaining_quantity', 0))
        if remaining < used_quantity:
            return Response({'error': 'Insufficient allocated stock in department'}, status=status.HTTP_400_BAD_REQUEST)

        DepartmentAllocationService.update(allocation['id'], {
            'used_quantity': int(allocation.get('used_quantity', 0)) + used_quantity,
            'remaining_quantity': remaining - used_quantity,
        })

        DepartmentConsumptionService.create({
            'department_id': allocation.get('department_id', ''),
            'allocation_id': allocation['id'],
            'item_id': allocation.get('item_id', ''),
            'used_quantity': used_quantity,
        })

        return Response({'message': 'Usage recorded successfully'})
