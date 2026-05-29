from rest_framework import serializers


class NotificationSerializer(serializers.Serializer):
    _id = serializers.SerializerMethodField()
    userUid = serializers.SerializerMethodField()
    type = serializers.CharField()
    title = serializers.CharField()
    message = serializers.CharField()
    itemId = serializers.SerializerMethodField()
    isRead = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()

    def get__id(self, obj):
        return obj.get('id', '')

    def get_userUid(self, obj):
        return obj.get('user_uid', '')

    def get_itemId(self, obj):
        return obj.get('item_id', '')

    def get_isRead(self, obj):
        return obj.get('is_read', False)

    def get_createdAt(self, obj):
        return obj.get('created_at', '')

    def get_updatedAt(self, obj):
        return obj.get('updated_at', '')
