from rest_framework import serializers


class InventoryItemSerializer(serializers.Serializer):
    _id = serializers.SerializerMethodField()
    name = serializers.CharField(required=False, default='')
    itemCode = serializers.SerializerMethodField()
    category = serializers.CharField(required=False, default='')
    location = serializers.CharField(required=False, default='')
    unit = serializers.CharField(required=False, default='')
    description = serializers.CharField(required=False, default='')
    manufacturer = serializers.CharField(required=False, default='')
    supplierId = serializers.SerializerMethodField()
    department = serializers.CharField(required=False, default='')
    barcode = serializers.CharField(required=False, default='')
    lotNumber = serializers.SerializerMethodField()
    batchNumber = serializers.SerializerMethodField()
    expiryDate = serializers.SerializerMethodField()
    totalQuantity = serializers.SerializerMethodField()
    availableQuantity = serializers.SerializerMethodField()
    issuedQuantity = serializers.SerializerMethodField()
    minimumThreshold = serializers.SerializerMethodField()
    isLowStock = serializers.SerializerMethodField()
    complianceStandards = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()
    createdBy = serializers.SerializerMethodField()
    updatedBy = serializers.SerializerMethodField()

    def get__id(self, obj):
        return obj.get('id', '')

    def get_itemCode(self, obj):
        return obj.get('item_code', '')

    def get_supplierId(self, obj):
        return obj.get('supplier_id')

    def get_lotNumber(self, obj):
        return obj.get('lot_number', '')

    def get_batchNumber(self, obj):
        return obj.get('batch_number', '')

    def get_expiryDate(self, obj):
        return obj.get('expiry_date')

    def get_totalQuantity(self, obj):
        return obj.get('total_quantity', 0)

    def get_availableQuantity(self, obj):
        return obj.get('available_quantity', 0)

    def get_issuedQuantity(self, obj):
        return obj.get('issued_quantity', 0)

    def get_minimumThreshold(self, obj):
        return obj.get('minimum_threshold', 10)

    def get_isLowStock(self, obj):
        return obj.get('is_low_stock', False)

    def get_complianceStandards(self, obj):
        return obj.get('compliance_standards', [])

    def get_createdAt(self, obj):
        return obj.get('created_at', '')

    def get_updatedAt(self, obj):
        return obj.get('updated_at', '')

    def get_createdBy(self, obj):
        return obj.get('created_by', '')

    def get_updatedBy(self, obj):
        return obj.get('updated_by', '')
