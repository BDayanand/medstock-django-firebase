from rest_framework import serializers


class SupplierSerializer(serializers.Serializer):
    _id = serializers.SerializerMethodField()
    name = serializers.CharField(required=False, default='')
    contactName = serializers.SerializerMethodField()
    contactEmail = serializers.SerializerMethodField()
    contactPhone = serializers.SerializerMethodField()
    address = serializers.CharField(required=False, default='')
    suppliedItems = serializers.SerializerMethodField()
    website = serializers.CharField(required=False, default='')
    payment_terms = serializers.CharField(required=False, default='')
    created_at = serializers.SerializerMethodField()
    updated_at = serializers.SerializerMethodField()

    def get__id(self, obj):
        return obj.get('id', '')

    def get_contactName(self, obj):
        return obj.get('contact_person', '')

    def get_contactEmail(self, obj):
        return obj.get('email', '')

    def get_contactPhone(self, obj):
        return obj.get('phone', '')

    def get_suppliedItems(self, obj):
        supplier_id = obj.get('id')
        if not supplier_id:
            return []
        from apps.core.firestore_services import InventoryService
        from apps.inventory.serializers import InventoryItemSerializer
        items = InventoryService.filter('supplier_id', supplier_id)
        return InventoryItemSerializer(items, many=True).data

    def get_created_at(self, obj):
        return obj.get('created_at', '')

    def get_updated_at(self, obj):
        return obj.get('updated_at', '')

    def to_internal_value(self, data):
        mapped = {}
        if 'name' in data:
            mapped['name'] = data['name']
        if 'contactName' in data:
            mapped['contact_person'] = data['contactName']
        if 'contactEmail' in data:
            mapped['email'] = data['contactEmail']
        if 'contactPhone' in data:
            mapped['phone'] = data['contactPhone']
        if 'address' in data:
            mapped['address'] = data['address']
        if 'notes' in data:
            mapped['payment_terms'] = data['notes']
        return super().to_internal_value(mapped)
