from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed
from firebase_admin import auth as firebase_auth
from apps.core.firestore_client import initialize_firebase_admin
from apps.core.firestore_services import UserService
import logging

logger = logging.getLogger(__name__)


class FirestoreUser:
    def __init__(self, data):
        self.uid = data.get('firebase_uid', data.get('id', ''))
        self.email = data.get('email', '')
        self.display_name = data.get('display_name', '')
        self.role = data.get('role', 'STAFF')
        self.department = data.get('department', '')
        self.is_authenticated = True
        self.is_active = True

    def __str__(self):
        return f"{self.display_name} ({self.email})"


class FirebaseAuthentication(TokenAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header.startswith('Bearer '):
            logger.debug('No Bearer token found in Authorization header: %r', auth_header)
            return None
        try:
            id_token = auth_header.split(' ', 1)[1].strip()
            if not id_token:
                raise AuthenticationFailed('Empty token')
        except IndexError:
            raise AuthenticationFailed('Invalid Authorization header format')
        try:
            initialize_firebase_admin()
            token_payload = firebase_auth.verify_id_token(id_token)
            uid = token_payload.get('uid')
            user_data, created = UserService.get_or_create(
                uid=uid,
                email=token_payload.get('email', ''),
                display_name=token_payload.get('name', ''),
            )
            user = FirestoreUser(user_data)
            request.firebase_token_payload = token_payload
            return (user, None)
        except firebase_auth.InvalidIdTokenError:
            logger.warning('Invalid Firebase token for request: %s', getattr(request, 'path', 'unknown'))
            raise AuthenticationFailed('Invalid Firebase token')
        except firebase_auth.ExpiredIdTokenError:
            logger.warning('Expired Firebase token for request: %s', getattr(request, 'path', 'unknown'))
            raise AuthenticationFailed('Firebase token has expired')
        except Exception as exc:
            logger.exception('Unexpected error during Firebase authentication')
            raise AuthenticationFailed('Authentication failed')
