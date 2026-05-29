from rest_framework import serializers
from apps.core.firestore_services import InventoryService


class TransactionSerializer(serializers.Serializer):
    _id = serializers.SerializerMethodField()
    itemId = serializers.SerializerMethodField()
    type = serializers.CharField(required=False, default='')
    status = serializers.CharField(required=False, default='')
    quantity = serializers.IntegerField(required=False, default=0)
    requesterUid = serializers.SerializerMethodField()
    requesterName = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    notes = serializers.SerializerMethodField()
    processedBy = serializers.SerializerMethodField()
    approvedAt = serializers.SerializerMethodField()
    linkedTransactionId = serializers.SerializerMethodField()
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()

    def get__id(self, obj):
        return obj.get('id', '')

    def get_itemId(self, obj):
        return obj.get('item_id', '')

    def get_requesterUid(self, obj):
        return obj.get('requester_uid', '')

    def get_requesterName(self, obj):
        return obj.get('requester_name', '')

    def get_processedBy(self, obj):
        return obj.get('processed_by')

    def get_approvedAt(self, obj):
        return obj.get('approved_at')

    def get_linkedTransactionId(self, obj):
        return obj.get('linked_transaction_id')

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

    def get_department(self, obj):
        return obj.get('department', '')

    def get_notes(self, obj):
        return obj.get('notes', '')

    def get_createdAt(self, obj):
        return obj.get('created_at', '')

    def get_updatedAt(self, obj):
        return obj.get('updated_at', '')
