from rest_framework import serializers


class ComplianceRecordSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    item_id = serializers.CharField()
    standards = serializers.JSONField()
    details = serializers.CharField()
    recorded_by = serializers.CharField()
    created_at = serializers.SerializerMethodField()
    updated_at = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', '')

    def get_created_at(self, obj):
        return obj.get('created_at', '')

    def get_updated_at(self, obj):
        return obj.get('updated_at', '')
