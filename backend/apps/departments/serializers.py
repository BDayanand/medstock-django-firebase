from rest_framework import serializers
from apps.core.firestore_services import InventoryService


class DepartmentSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    name = serializers.CharField(required=False, default='')
    description = serializers.CharField(required=False, default='')
    contact_info = serializers.CharField(required=False, default='')
    created_at = serializers.SerializerMethodField()
    updated_at = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', '')

    def get_created_at(self, obj):
        return obj.get('created_at', '')

    def get_updated_at(self, obj):
        return obj.get('updated_at', '')


class DepartmentAllocationSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    departmentId = serializers.SerializerMethodField()
    itemId = serializers.SerializerMethodField()
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    allocatedQuantity = serializers.SerializerMethodField()
    usedQuantity = serializers.SerializerMethodField()
    remainingQuantity = serializers.SerializerMethodField()
    allocatedBy = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', '')

    def get_departmentId(self, obj):
        return obj.get('department_id', '')

    def get_itemId(self, obj):
        return obj.get('item_id', '')

    def get_allocatedQuantity(self, obj):
        return obj.get('allocated_quantity', 0)

    def get_usedQuantity(self, obj):
        return obj.get('used_quantity', 0)

    def get_remainingQuantity(self, obj):
        return obj.get('remaining_quantity', 0)

    def get_allocatedBy(self, obj):
        return obj.get('allocated_by', '')

    def get_itemName(self, obj):
        item_id = obj.get('item_id')
        if not item_id:
            return "Unknown Item"
        item = InventoryService.get_by_id(item_id)
        return item.get('name', "Unknown Item") if item else "Unknown Item"

    def get_itemCode(self, obj):
        item_id = obj.get('item_id')
        if not item_id:
            return "---"
        item = InventoryService.get_by_id(item_id)
        return item.get('item_code', "---") if item else "---"

    def get_createdAt(self, obj):
        return obj.get('created_at', '')

    def get_updatedAt(self, obj):
        return obj.get('updated_at', '')


class DepartmentConsumptionSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    departmentId = serializers.SerializerMethodField()
    allocationId = serializers.SerializerMethodField()
    itemId = serializers.SerializerMethodField()
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    usedQuantity = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', '')

    def get_departmentId(self, obj):
        return obj.get('department_id', '')

    def get_allocationId(self, obj):
        return obj.get('allocation_id', '')

    def get_itemId(self, obj):
        return obj.get('item_id', '')

    def get_usedQuantity(self, obj):
        return obj.get('used_quantity', 0)

    def get_itemName(self, obj):
        item_id = obj.get('item_id')
        if not item_id:
            return "Unknown Item"
        item = InventoryService.get_by_id(item_id)
        return item.get('name', "Unknown Item") if item else "Unknown Item"

    def get_itemCode(self, obj):
        item_id = obj.get('item_id')
        if not item_id:
            return "---"
        item = InventoryService.get_by_id(item_id)
        return item.get('item_code', "---") if item else "---"

    def get_createdAt(self, obj):
        return obj.get('created_at', '')
