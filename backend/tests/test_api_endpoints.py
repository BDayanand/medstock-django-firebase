import os
import django
import pytest
from unittest.mock import patch

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'
django.setup()

from rest_framework.test import APIClient
from apps.core.auth import FirestoreUser

@pytest.fixture
def api_client():
    client = APIClient()
    return client

@pytest.fixture
def mock_admin_user():
    user = FirestoreUser({
        'firebase_uid': 'test-admin-uid',
        'email': 'admin@test.com',
        'display_name': 'Test Admin',
        'role': 'ADMIN',
        'department': 'Cardiology'
    })
    return user

@pytest.fixture
def authenticated_client(api_client, mock_admin_user):
    # Mock authentication to return the admin user
    with patch('apps.core.auth.FirebaseAuthentication.authenticate', return_value=(mock_admin_user, None)):
        api_client.credentials(HTTP_AUTHORIZATION='Bearer test-token')
        yield api_client

@pytest.fixture
def mock_staff_user():
    user = FirestoreUser({
        'firebase_uid': 'test-staff-uid',
        'email': 'staff@test.com',
        'display_name': 'Test Staff',
        'role': 'STAFF',
        'department': 'Emergency'
    })
    return user

@pytest.fixture
def staff_client(api_client, mock_staff_user):
    # Mock authentication to return the staff user
    with patch('apps.core.auth.FirebaseAuthentication.authenticate', return_value=(mock_staff_user, None)):
        api_client.credentials(HTTP_AUTHORIZATION='Bearer test-token')
        yield api_client

def test_root_and_public_endpoints(api_client):
    # Public root URL
    response = api_client.get('/')
    assert response.status_code == 200
    
    # Public health check
    response = api_client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'healthy'
    
    # Public api index
    response = api_client.get('/api')
    assert response.status_code == 200

def test_auth_endpoints(authenticated_client):
    # me endpoint
    with patch('apps.core.firestore_services.UserService.get_by_firebase_uid', return_value={
        'id': 'test-admin-uid', 'firebase_uid': 'test-admin-uid', 'email': 'admin@test.com', 'role': 'ADMIN'
    }):
        response = authenticated_client.get('/api/auth/me')
        assert response.status_code == 200

    # sync user
    with patch('apps.core.firestore_services.UserService.update', return_value={'role': 'ADMIN'}):
        with patch('apps.core.firestore_services.UserService.get_by_firebase_uid', return_value={
            'id': 'test-admin-uid', 'firebase_uid': 'test-admin-uid', 'email': 'admin@test.com', 'role': 'ADMIN', 'display_name': 'Test Admin'
        }):
            response = authenticated_client.post('/api/auth/sync', {'displayName': 'Test Admin'})
            assert response.status_code == 200

def test_dashboard_metrics(authenticated_client):
    # dashboard metrics
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/dashboard/metrics')
        assert response.status_code == 200
        
    # category breakdown
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/dashboard/category-breakdown')
        assert response.status_code == 200

    # monthly usage
    with patch('apps.core.firestore_services.TransactionService.get_all', return_value=[]):
        response = authenticated_client.get('/api/dashboard/monthly-usage')
        assert response.status_code == 200

    # low stock
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/dashboard/low-stock')
        assert response.status_code == 200

def test_inventory_endpoints(authenticated_client):
    # list
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/inventory')
        assert response.status_code == 200

    # retrieve
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value={'id': 'item-1', 'name': 'Item 1', 'total_quantity': 10}):
        response = authenticated_client.get('/api/inventory/item-1')
        assert response.status_code == 200

    # create
    with patch('apps.core.firestore_services.InventoryService.create', return_value={'id': 'item-1', 'name': 'New Item', 'total_quantity': 10}):
        with patch('apps.core.firestore_services.AuditService.log') as mock_log:
            response = authenticated_client.post('/api/inventory', {
                'name': 'New Item', 'itemCode': 'NEW-001', 'category': 'PPE', 'quantity': 10
            })
            assert response.status_code == 201

    # update
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value={'id': 'item-1', 'name': 'Item 1', 'total_quantity': 10}):
        with patch('apps.core.firestore_services.InventoryService.update'):
            response = authenticated_client.put('/api/inventory/item-1', {
                'name': 'Updated Name', 'quantity': 15
            })
            assert response.status_code == 200

def test_suppliers_endpoints(authenticated_client):
    # list
    with patch('apps.core.firestore_services.SupplierService.get_all', return_value=[]):
        response = authenticated_client.get('/api/suppliers')
        assert response.status_code == 200

    # create
    with patch('apps.core.firestore_services.SupplierService.create', return_value={'id': 'sup-1', 'name': 'Supplier 1'}):
        response = authenticated_client.post('/api/suppliers', {
            'name': 'Supplier 1', 'email': 'sup@test.com'
        })
        assert response.status_code == 201

    # update
    with patch('apps.core.firestore_services.SupplierService.get_by_id', return_value={'id': 'sup-1', 'name': 'Supplier 1'}):
        with patch('apps.core.firestore_services.SupplierService.update'):
            response = authenticated_client.put('/api/suppliers/sup-1', {
                'name': 'Updated Supplier'
            })
            assert response.status_code == 200

def test_transactions_endpoints(authenticated_client):
    # list
    with patch('apps.core.firestore_services.TransactionService.get_all', return_value=[]):
        response = authenticated_client.get('/api/transactions')
        assert response.status_code == 200

    # issue
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value={'id': 'item-1', 'available_quantity': 100}):
        with patch('apps.core.firestore_services.InventoryService.update'):
            with patch('apps.core.firestore_services.TransactionService.create', return_value={'id': 'tx-1', 'item_id': 'item-1', 'type': 'ISSUE'}):
                response = authenticated_client.post('/api/transactions/issue', {
                    'itemId': 'item-1', 'quantity': 5, 'department': 'Emergency'
                })
                assert response.status_code == 201

    # return
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value={'id': 'item-1', 'issued_quantity': 10}):
        with patch('apps.core.firestore_services.InventoryService.update'):
            with patch('apps.core.firestore_services.TransactionService.create', return_value={'id': 'tx-2', 'item_id': 'item-1', 'type': 'RETURN'}):
                response = authenticated_client.post('/api/transactions/return', {
                    'itemId': 'item-1', 'quantity': 2
                })
                assert response.status_code == 201

    # restock
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value={'id': 'item-1', 'total_quantity': 50, 'available_quantity': 50}):
        with patch('apps.core.firestore_services.InventoryService.update'):
            with patch('apps.core.firestore_services.TransactionService.create', return_value={'id': 'tx-3', 'item_id': 'item-1', 'type': 'RESTOCK'}):
                response = authenticated_client.post('/api/transactions/restock', {
                    'itemId': 'item-1', 'quantity': 20
                })
                assert response.status_code == 201

def test_departments_endpoints(authenticated_client):
    # list
    with patch('apps.core.firestore_services.DepartmentService.get_all', return_value=[]):
        response = authenticated_client.get('/api/departments')
        assert response.status_code == 200

    # create
    with patch('apps.core.firestore_services.DepartmentService.create', return_value={'id': 'dep-1', 'name': 'Cardiology'}):
        response = authenticated_client.post('/api/departments', {'name': 'Cardiology'})
        assert response.status_code == 201

    # retrieve allocations
    with patch('apps.core.firestore_services.DepartmentService.get_by_id', return_value={'id': 'dep-1', 'name': 'Cardiology'}):
        with patch('apps.core.firestore_services.DepartmentAllocationService.filter', return_value=[]):
            response = authenticated_client.get('/api/departments/dep-1/allocations')
            assert response.status_code == 200

def test_compliance_endpoints(authenticated_client):
    # standards list
    response = authenticated_client.get('/api/compliance/standards')
    assert response.status_code == 200
    assert 'standards' in response.json()

    # summary
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/compliance/summary')
        assert response.status_code == 200
        assert 'compliancePercentage' in response.json()

    # non-compliant items
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/compliance/non-compliant')
        assert response.status_code == 200
        assert 'items' in response.json()

    # report
    with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
        response = authenticated_client.get('/api/compliance/report')
        assert response.status_code == 200
        assert 'items' in response.json()

    # audit logs
    with patch('apps.core.firestore_services.ComplianceService.get_all', return_value=[]):
        with patch('apps.core.firestore_services.InventoryService.get_all', return_value=[]):
            response = authenticated_client.get('/api/compliance/audit-log')
            assert response.status_code == 200
            assert 'logs' in response.json()

    # item compliance retrieve and update
    item_mock = {'id': 'item-1', 'item_code': 'ITEM-001', 'name': 'Item 1', 'compliance_standards': ['ISO 13485']}
    with patch('apps.core.firestore_services.InventoryService.get_by_id', return_value=item_mock):
        response = authenticated_client.get('/api/compliance/items/item-1')
        assert response.status_code == 200
        assert response.json()['item']['_id'] == 'item-1'

        with patch('apps.core.firestore_services.InventoryService.update') as mock_update:
            with patch('apps.core.firestore_services.ComplianceService.create', return_value={'id': 'rec-1', 'item_id': 'item-1', 'standards': ['CE Marking']}):
                response = authenticated_client.post('/api/compliance/items/item-1', {
                    'standards': ['CE Marking'],
                    'details': 'Meets European standards'
                }, format='json')
                assert response.status_code == 201
                assert response.json()['record']['_id'] == 'rec-1'

def test_audit_logs_endpoint(authenticated_client):
    # Retrieve audit logs
    mock_logs = [
        {
            'id': 'log-1',
            'user_uid': 'test-admin-uid',
            'action': 'CREATE',
            'resource_type': 'InventoryItem',
            'resource_id': 'item-1',
            'details': {'name': 'Test Item'},
            'created_at': '2026-05-29T12:00:00Z'
        }
    ]
    with patch('apps.core.firestore_services.AuditService.get_all', return_value=mock_logs):
        response = authenticated_client.get('/api/audit')
        assert response.status_code == 200
        data = response.json()
        assert 'logs' in data
        assert len(data['logs']) == 1
        log = data['logs'][0]
        assert log['_id'] == 'log-1'
        assert log['userUid'] == 'test-admin-uid'
        assert log['action'] == 'CREATE'
        assert log['resourceType'] == 'InventoryItem'
        assert log['resourceId'] == 'item-1'
        assert log['details'] == {'name': 'Test Item'}
        # Check compatibility fields
        assert log['method'] == 'POST'
        assert log['path'] == '/api/inventory/item-1'
        assert log['statusCode'] == 201

def test_staff_permissions(staff_client):
    # STAFF should NOT be allowed to view audit logs
    response = staff_client.get('/api/audit')
    assert response.status_code == 403

    # STAFF should NOT be allowed to create departments
    response = staff_client.post('/api/departments', {'name': 'Cardiology'})
    assert response.status_code == 403

    # STAFF should NOT be allowed to allocate items
    response = staff_client.post('/api/departments/dep-1/allocate', {'itemId': 'item-1', 'quantity': 10})
    assert response.status_code == 403

    # STAFF should NOT be allowed to restock items
    response = staff_client.post('/api/transactions/restock', {'itemId': 'item-1', 'quantity': 10})
    assert response.status_code == 403



