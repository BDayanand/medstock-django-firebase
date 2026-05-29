from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Permission class for admin users
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'ADMIN'
        )


class IsAdminOrStaff(BasePermission):
    """
    Permission class for admin and staff users
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['ADMIN', 'STAFF']
        )


class IsAuthenticated(BasePermission):
    """
    Permission class for any authenticated user
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
