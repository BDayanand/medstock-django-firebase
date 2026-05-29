from rest_framework import serializers


class WastageRecordSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    item_id = serializers.CharField()
    item_code = serializers.CharField()
    quantity = serializers.IntegerField()
    reason = serializers.CharField()
    recorded_by = serializers.CharField()
    notes = serializers.CharField()
    created_at = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', '')

    def get_created_at(self, obj):
        return obj.get('created_at', '')
