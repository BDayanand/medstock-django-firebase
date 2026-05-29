from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsAdmin
from apps.core.firestore_services import UserService
from apps.auth_app.serializers import UserSerializer


class UserViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def sync(self, request):
        current_user = request.user
        payload = request.data or {}

        users_list = UserService.get_all()
        users_count = len(users_list)
        requested_role = str(payload.get('role', current_user.role)).upper()

        if requested_role not in ['ADMIN', 'STAFF']:
            requested_role = 'STAFF'

        if requested_role == 'ADMIN':
            if users_count > 10 and current_user.role != 'ADMIN':
                requested_role = current_user.role

        display_name = (
            payload.get('displayName') or
            payload.get('display_name') or
            current_user.display_name
        )
        department = (
            payload.get('department') or
            current_user.department
        )

        update_data = {
            'display_name': display_name,
            'department': department,
            'role': requested_role,
        }
        UserService.update(current_user.uid, update_data)
        user_data = UserService.get_by_firebase_uid(current_user.uid)

        serializer = UserSerializer(user_data)
        return Response({'user': serializer.data})

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        user_data = UserService.get_by_firebase_uid(request.user.uid)
        if not user_data:
            return Response({'error': 'User not found'}, status=404)
        serializer = UserSerializer(user_data)
        return Response({'user': serializer.data})

    @action(detail=False, methods=['get'], permission_classes=[IsAdmin])
    def list_users(self, request):
        users = UserService.get_all(order_by='created_at')
        serializer = UserSerializer(users, many=True)
        return Response({'users': serializer.data})

    @action(detail=False, methods=['patch'], permission_classes=[IsAdmin], url_path='(?P<uid>[^/.]+)/role')
    def update_role(self, request, uid=None):
        user_data = UserService.get_by_firebase_uid(uid)
        if not user_data:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        new_role = str(request.data.get('role', '')).upper()
        if new_role not in ['ADMIN', 'STAFF']:
            return Response(
                {'error': 'Invalid role'},
                status=status.HTTP_400_BAD_REQUEST
            )

        UserService.update_role(uid, new_role)
        user_data['role'] = new_role
        serializer = UserSerializer(user_data)
        return Response({'user': serializer.data})
