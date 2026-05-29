from rest_framework import viewsets, status
from rest_framework.response import Response
from apps.suppliers.serializers import SupplierSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.core.firestore_services import SupplierService


class SupplierViewSet(viewsets.ViewSet):

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        suppliers = SupplierService.get_all(order_by='name')
        serializer = SupplierSerializer(suppliers, many=True)
        return Response({'suppliers': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        supplier = SupplierService.get_by_id(kwargs.get('pk'))
        if not supplier:
            return Response({'error': 'Supplier not found'}, status=404)
        serializer = SupplierSerializer(supplier)
        return Response({'supplier': serializer.data})

    def create(self, request, *args, **kwargs):
        data = request.data
        mapped = {
            'name': data.get('name', ''),
            'contact_person': data.get('contactName', data.get('contact_person', '')),
            'email': data.get('contactEmail', data.get('email', '')),
            'phone': data.get('contactPhone', data.get('phone', '')),
            'address': data.get('address', ''),
            'website': data.get('website', ''),
            'payment_terms': data.get('notes', data.get('payment_terms', '')),
        }
        supplier = SupplierService.create(mapped)
        serializer = SupplierSerializer(supplier)
        return Response({'supplier': serializer.data}, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = SupplierService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Supplier not found'}, status=404)
        data = request.data
        mapped = {
            'name': data.get('name', instance.get('name')),
            'contact_person': data.get('contactName', data.get('contact_person', instance.get('contact_person', ''))),
            'email': data.get('contactEmail', data.get('email', instance.get('email', ''))),
            'phone': data.get('contactPhone', data.get('phone', instance.get('phone', ''))),
            'address': data.get('address', instance.get('address', '')),
            'website': data.get('website', instance.get('website', '')),
            'payment_terms': data.get('notes', data.get('payment_terms', instance.get('payment_terms', ''))),
        }
        SupplierService.update(instance['id'], mapped)
        updated_instance = SupplierService.get_by_id(instance['id'])
        serializer = SupplierSerializer(updated_instance)
        return Response({'supplier': serializer.data})

    def destroy(self, request, *args, **kwargs):
        instance = SupplierService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Supplier not found'}, status=404)
        SupplierService.delete(instance['id'])
        return Response({'message': 'Supplier deleted successfully'}, status=status.HTTP_200_OK)
