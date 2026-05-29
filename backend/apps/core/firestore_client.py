import os
import json
import firebase_admin
from firebase_admin import credentials, firestore

_firebase_initialized = False
_firestore_client = None


def initialize_firebase_admin():
    global _firebase_initialized
    if _firebase_initialized:
        return
    try:
        firebase_admin.get_app()
        _firebase_initialized = True
        return
    except ValueError:
        pass
    service_account_json = os.getenv('FIREBASE_SERVICE_ACCOUNT_JSON', '')
    project_id = os.getenv('FIREBASE_PROJECT_ID', '')
    if not service_account_json:
        raise RuntimeError('FIREBASE_SERVICE_ACCOUNT_JSON environment variable not set')
    try:
        service_account_info = json.loads(service_account_json)
    except json.JSONDecodeError as exc:
        raise RuntimeError('Invalid FIREBASE_SERVICE_ACCOUNT_JSON format') from exc
    cred = credentials.Certificate(service_account_info)
    firebase_admin.initialize_app(cred, {'projectId': project_id})
    _firebase_initialized = True


def get_firestore_client():
    global _firestore_client
    if _firestore_client is None:
        initialize_firebase_admin()
        _firestore_client = firestore.client()
    return _firestore_client


def reset_client():
    global _firestore_client, _firebase_initialized
    _firestore_client = None
    _firebase_initialized = False
