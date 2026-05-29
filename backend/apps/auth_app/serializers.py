from rest_framework import serializers


class UserSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    uid = serializers.SerializerMethodField()
    email = serializers.CharField(required=False, default='')
    display_name = serializers.CharField(required=False, default='')
    role = serializers.CharField(required=False, default='')
    department = serializers.CharField(required=False, default='')
    created_at = serializers.SerializerMethodField()
    updated_at = serializers.SerializerMethodField()

    def get_id(self, obj):
        return obj.get('id', obj.get('firebase_uid', ''))

    def get_uid(self, obj):
        return obj.get('firebase_uid', obj.get('id', ''))

    def get_created_at(self, obj):
        return obj.get('created_at', '')

    def get_updated_at(self, obj):
        return obj.get('updated_at', '')
