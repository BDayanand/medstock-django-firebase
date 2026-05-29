from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that ensures consistent error response format
    """
    response = exception_handler(exc, context)
    
    if response is None:
        return Response(
            {'error': 'An unexpected error occurred'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    if response.status_code >= 500:
        return Response(
            {'error': 'Internal server error'},
            status=response.status_code
        )
    
    if response.status_code == 401:
        return Response(
            {'error': 'Unauthorized'},
            status=response.status_code
        )
    
    if response.status_code == 403:
        return Response(
            {'error': 'Forbidden'},
            status=response.status_code
        )
    
    if response.status_code == 404:
        return Response(
            {'error': 'Not found'},
            status=response.status_code
        )
    
    return response
