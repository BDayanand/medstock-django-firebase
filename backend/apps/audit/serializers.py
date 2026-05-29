from rest_framework import serializers


class AuditLogSerializer(serializers.Serializer):
    _id = serializers.SerializerMethodField()
    userUid = serializers.SerializerMethodField()
    action = serializers.CharField()
    resourceType = serializers.SerializerMethodField()
    resourceId = serializers.SerializerMethodField()
    details = serializers.JSONField()
    createdAt = serializers.SerializerMethodField()
    
    # Compatibility fields for legacy frontend expectations
    method = serializers.SerializerMethodField()
    path = serializers.SerializerMethodField()
    statusCode = serializers.SerializerMethodField()

    def get__id(self, obj):
        return obj.get('id', '')

    def get_userUid(self, obj):
        return obj.get('user_uid', '')

    def get_resourceType(self, obj):
        return obj.get('resource_type', '')

    def get_resourceId(self, obj):
        return obj.get('resource_id', '')

    def get_createdAt(self, obj):
        return obj.get('created_at', '')

    def get_method(self, obj):
        action = obj.get('action', '')
        if action == 'CREATE':
            return 'POST'
        elif action == 'UPDATE':
            return 'PUT'
        elif action == 'DELETE':
            return 'DELETE'
        return 'POST'

    def get_path(self, obj):
        res_type = obj.get('resource_type', '')
        res_id = obj.get('resource_id', '')
        if res_type == 'InventoryItem':
            return f'/api/inventory/{res_id}' if res_id else '/api/inventory'
        elif res_type == 'Supplier':
            return f'/api/suppliers/{res_id}' if res_id else '/api/suppliers'
        elif res_type == 'Transaction':
            return f'/api/transactions/{res_id}' if res_id else '/api/transactions'
        elif res_type == 'Department':
            return f'/api/departments/{res_id}' if res_id else '/api/departments'
        elif res_type == 'Compliance':
            return f'/api/compliance/{res_id}' if res_id else '/api/compliance'
        
        if res_type:
            clean_type = res_type.lower()
            if not clean_type.endswith('s'):
                clean_type += 's'
            return f'/api/{clean_type}/{res_id}' if res_id else f'/api/{clean_type}'
        return '/api/system'

    def get_statusCode(self, obj):
        action = obj.get('action', '')
        if action == 'CREATE':
            return 201
        return 200

