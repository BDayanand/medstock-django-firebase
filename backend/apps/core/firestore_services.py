from datetime import datetime, timezone
from apps.core.firestore_client import get_firestore_client


def _now():
    return datetime.now(timezone.utc).isoformat()


class FirestoreService:
    COLLECTION_NAME = None

    @classmethod
    def _col(cls):
        return get_firestore_client().collection(cls.COLLECTION_NAME)

    @classmethod
    def get_all(cls, order_by=None, direction='DESCENDING', limit=None):
        query = cls._col()
        if order_by:
            query = query.order_by(order_by, direction=direction)
        if limit:
            query = query.limit(limit)
        docs = query.stream()
        return [cls._doc_to_dict(doc) for doc in docs]

    @classmethod
    def get_by_id(cls, doc_id):
        doc = cls._col().document(str(doc_id)).get()
        if doc.exists:
            return cls._doc_to_dict(doc)
        return None

    @classmethod
    def get_by_field(cls, field, value):
        docs = cls._col().where(field, '==', value).limit(1).stream()
        for doc in docs:
            return cls._doc_to_dict(doc)
        return None

    @classmethod
    def filter(cls, field, value, order_by=None, direction='DESCENDING', limit=None):
        query = cls._col().where(field, '==', value)
        if order_by:
            query = query.order_by(order_by, direction=direction)
        if limit:
            query = query.limit(limit)
        return [cls._doc_to_dict(doc) for doc in query.stream()]

    @classmethod
    def filter_multi(cls, filters, order_by=None, direction='DESCENDING', limit=None):
        query = cls._col()
        for field, value in filters:
            query = query.where(field, '==', value)
        if order_by:
            query = query.order_by(order_by, direction=direction)
        if limit:
            query = query.limit(limit)
        return [cls._doc_to_dict(doc) for doc in query.stream()]

    @classmethod
    def filter_in(cls, field, values, order_by=None, direction='DESCENDING', limit=None):
        query = cls._col().where(field, 'in', values)
        if order_by:
            query = query.order_by(order_by, direction=direction)
        if limit:
            query = query.limit(limit)
        return [cls._doc_to_dict(doc) for doc in query.stream()]

    @classmethod
    def filter_range(cls, field, gte=None, lte=None, order_by=None, direction='DESCENDING', limit=None):
        query = cls._col()
        if gte is not None:
            query = query.where(field, '>=', gte)
        if lte is not None:
            query = query.where(field, '<=', lte)
        if order_by:
            query = query.order_by(order_by, direction=direction)
        if limit:
            query = query.limit(limit)
        return [cls._doc_to_dict(doc) for doc in query.stream()]

    @classmethod
    def filter_or_none(cls, field1, value1, field2, value2, order_by=None, direction='DESCENDING', limit=None):
        results = []
        seen = set()
        for docs in [
            cls._col().where(field1, '==', value1).stream(),
            cls._col().where(field2, '==', value2).stream(),
        ]:
            for doc in docs:
                if doc.id not in seen:
                    seen.add(doc.id)
                    results.append(cls._doc_to_dict(doc))
        if order_by:
            reverse = direction == 'DESCENDING'
            results.sort(key=lambda x: x.get(order_by, ''), reverse=reverse)
        if limit:
            results = results[:limit]
        return results

    @classmethod
    def create(cls, data, doc_id=None):
        data = {k: v for k, v in data.items()}
        now = _now()
        if 'created_at' not in data:
            data['created_at'] = now
        if 'updated_at' not in data:
            data['updated_at'] = now
        if doc_id:
            cls._col().document(doc_id).set(data)
            data['id'] = doc_id
        else:
            _, doc_ref = cls._col().add(data)
            data['id'] = doc_ref.id
        return data

    @classmethod
    def update(cls, doc_id, data):
        data = {k: v for k, v in data.items() if k != 'id'}
        data['updated_at'] = _now()
        cls._col().document(str(doc_id)).update(data)
        data['id'] = doc_id
        return data

    @classmethod
    def delete(cls, doc_id):
        cls._col().document(str(doc_id)).delete()

    @classmethod
    def count(cls):
        return len(list(cls._col().stream()))

    @classmethod
    def _doc_to_dict(cls, doc):
        data = doc.to_dict() or {}
        data['id'] = doc.id
        return data


class UserService(FirestoreService):
    COLLECTION_NAME = 'users'

    @classmethod
    def get_by_firebase_uid(cls, uid):
        return cls.get_by_field('firebase_uid', uid)

    @classmethod
    def get_or_create(cls, uid, email='', display_name='', role='STAFF', department=''):
        user = cls.get_by_firebase_uid(uid)
        if user:
            return user, False
        data = {
            'firebase_uid': uid,
            'email': email,
            'display_name': display_name,
            'role': role,
            'department': department,
            'is_active': True,
        }
        return cls.create(data, doc_id=uid), True

    @classmethod
    def update_role(cls, uid, new_role):
        return cls.update(uid, {'role': new_role})


class InventoryService(FirestoreService):
    COLLECTION_NAME = 'inventory'

    @classmethod
    def get_by_item_code(cls, code):
        return cls.get_by_field('item_code', code)

    @classmethod
    def search(cls, search_term, search_fields=None):
        if not search_term:
            return cls.get_all(order_by='updated_at')
        search_term = search_term.lower()
        all_items = cls.get_all()
        if not search_fields:
            search_fields = ['name', 'item_code', 'category', 'location']
        results = []
        for item in all_items:
            for field in search_fields:
                val = str(item.get(field, '')).lower()
                if search_term in val:
                    results.append(item)
                    break
        results.sort(key=lambda x: x.get('updated_at', ''), reverse=True)
        return results

    @classmethod
    def get_expiring(cls, today, cutoff_date):
        items = cls.get_all()
        results = []
        for item in items:
            expiry = item.get('expiry_date')
            if expiry and today <= expiry <= cutoff_date and item.get('available_quantity', 0) > 0:
                results.append(item)
        results.sort(key=lambda x: x.get('expiry_date', ''))
        return results

    @classmethod
    def get_expired(cls, today):
        items = cls.get_all()
        results = []
        for item in items:
            expiry = item.get('expiry_date')
            if expiry and expiry < today and item.get('available_quantity', 0) > 0:
                results.append(item)
        results.sort(key=lambda x: x.get('expiry_date', ''))
        return results


class TransactionService(FirestoreService):
    COLLECTION_NAME = 'transactions'


class SupplierService(FirestoreService):
    COLLECTION_NAME = 'suppliers'


class DepartmentService(FirestoreService):
    COLLECTION_NAME = 'departments'

    @classmethod
    def get_or_create_allocation(cls, department_id, item_id, defaults=None):
        allocations = cls.filter_multi([
            ('department_id', department_id),
            ('item_id', item_id),
        ])
        if allocations:
            return allocations[0], False
        data = dict(defaults or {})
        data['department_id'] = department_id
        data['item_id'] = item_id
        return cls.create(data), True


class DepartmentAllocationService(FirestoreService):
    COLLECTION_NAME = 'department_allocations'


class DepartmentConsumptionService(FirestoreService):
    COLLECTION_NAME = 'department_consumptions'


class ExpiryService(FirestoreService):
    COLLECTION_NAME = 'expiry_records'


class ComplianceService(FirestoreService):
    COLLECTION_NAME = 'compliance'


class NotificationService(FirestoreService):
    COLLECTION_NAME = 'notifications'


class AuditService(FirestoreService):
    COLLECTION_NAME = 'audit_logs'

    @classmethod
    def log(cls, user_uid, action, resource_type, resource_id, details=None):
        try:
            cls.create({
                'user_uid': user_uid,
                'action': action,
                'resource_type': resource_type,
                'resource_id': str(resource_id),
                'details': details or {},
                'ip_address': '',
            })
        except Exception:
            pass
