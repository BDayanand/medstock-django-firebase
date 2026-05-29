# Firestore Schema Documentation — MedStock

## Overview

MedStock uses Firebase Firestore as its primary data store. The Django ORM has been fully replaced with direct Firestore operations via the Firestore service abstraction layer.

## Collections

### `users`
Stores user profiles synced from Firebase Authentication.

| Field | Type | Description |
|-------|------|-------------|
| `firebase_uid` | string | Firebase user UID (used as document ID) |
| `email` | string | User's email address |
| `display_name` | string | Display name |
| `role` | string | `ADMIN` or `STAFF` |
| `department` | string | User's department |
| `is_active` | boolean | Whether user is active |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `inventory`
Inventory items (equipment, consumables, PPE, etc.).

| Field | Type | Description |
|-------|------|-------------|
| `item_code` | string | Unique item code (e.g. "SG-001") |
| `name` | string | Item name |
| `category` | string | Category (PPE, Equipment, Consumables, etc.) |
| `location` | string | Storage location |
| `unit` | string | Unit of measurement (boxes, pcs, etc.) |
| `description` | string | Item description |
| `manufacturer` | string | Manufacturer name |
| `supplier_id` | string | Reference to supplier document ID |
| `department` | string | Assigned department |
| `barcode` | string | Barcode number |
| `lot_number` | string | Lot number |
| `batch_number` | string | Batch number |
| `expiry_date` | string (ISO date) | Expiry date (null if non-expiring) |
| `total_quantity` | integer | Total stock quantity |
| `available_quantity` | integer | Currently available quantity |
| `issued_quantity` | integer | Quantity issued to departments |
| `minimum_threshold` | integer | Low stock threshold |
| `is_low_stock` | boolean | True if available_quantity <= minimum_threshold |
| `compliance_standards` | array of strings | ISO/FDA/WHO compliance standards |
| `usage_history` | array | Historical usage data |
| `created_by` | string | User UID who created the item |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_by` | string | User UID who last updated |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `transactions`
Inventory movement records (Issue, Return, Restock, Request).

| Field | Type | Description |
|-------|------|-------------|
| `item_id` | string | Reference to inventory document ID |
| `type` | string | `ISSUE`, `RETURN`, `RESTOCK`, or `REQUEST` |
| `status` | string | `PENDING`, `APPROVED`, `COMPLETED`, or `REJECTED` |
| `quantity` | integer | Transaction quantity |
| `requester_uid` | string | Firebase UID of requester |
| `requester_name` | string | Display name of requester |
| `department` | string | Department associated with transaction |
| `notes` | string | Additional notes |
| `processed_by` | string | UID of user who processed the transaction |
| `approved_at` | string (ISO datetime) | Approval timestamp |
| `linked_transaction_id` | string | Reference to related transaction |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `suppliers`
Vendor/supplier information.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Supplier name |
| `contact_person` | string | Contact person name |
| `phone` | string | Phone number |
| `email` | string | Email address |
| `address` | string | Physical address |
| `city` | string | City |
| `state` | string | State |
| `country` | string | Country |
| `website` | string | Website URL |
| `payment_terms` | string | Payment terms |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `departments`
Medical college departments.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Department name |
| `description` | string | Department description |
| `contact_info` | string | Contact information |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `department_allocations`
Stock allocated from inventory to departments.

| Field | Type | Description |
|-------|------|-------------|
| `department_id` | string | Reference to department document ID |
| `item_id` | string | Reference to inventory document ID |
| `allocated_quantity` | integer | Total quantity allocated |
| `used_quantity` | integer | Quantity used so far |
| `remaining_quantity` | integer | Quantity remaining |
| `allocated_by` | string | UID of user who allocated |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `department_consumptions`
Records of actual consumption by departments.

| Field | Type | Description |
|-------|------|-------------|
| `department_id` | string | Reference to department document ID |
| `allocation_id` | string | Reference to allocation document ID |
| `item_id` | string | Reference to inventory document ID |
| `used_quantity` | integer | Quantity consumed |
| `created_at` | string (ISO datetime) | Creation timestamp |

### `expiry_records`
Wastage/expiry tracking records.

| Field | Type | Description |
|-------|------|-------------|
| `item_id` | string | Reference to inventory document ID |
| `item_code` | string | Item code (denormalized for quick lookup) |
| `quantity` | integer | Wasted/expired quantity |
| `reason` | string | Reason (e.g. "Expired", "Damaged") |
| `recorded_by` | string | UID of user who recorded |
| `notes` | string | Additional notes |
| `created_at` | string (ISO datetime) | Creation timestamp |

### `compliance`
Compliance audit records (ISO/FDA/WHO).

| Field | Type | Description |
|-------|------|-------------|
| `item_id` | string | Reference to inventory document ID |
| `standards` | array of strings | Compliance standards applied |
| `details` | string | Audit details |
| `recorded_by` | string | UID of user who recorded |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `notifications`
System notifications (low stock, expiry alerts, etc.).

| Field | Type | Description |
|-------|------|-------------|
| `user_uid` | string | Target user's Firebase UID |
| `type` | string | `LOW_STOCK`, `EXPIRY_ALERT`, or `TRANSACTION` |
| `title` | string | Notification title |
| `message` | string | Notification message body |
| `item_id` | string | Related inventory item ID |
| `is_read` | boolean | Read status |
| `created_at` | string (ISO datetime) | Creation timestamp |
| `updated_at` | string (ISO datetime) | Last update timestamp |

### `audit_logs`
Full audit trail for all operations.

| Field | Type | Description |
|-------|------|-------------|
| `user_uid` | string | User who performed the action |
| `action` | string | `CREATE`, `UPDATE`, `DELETE`, `ISSUE`, `RETURN`, `VIEW` |
| `resource_type` | string | Type of resource (e.g. "InventoryItem") |
| `resource_id` | string | Document ID of the resource |
| `details` | object | Additional context (JSON) |
| `ip_address` | string | Client IP address |
| `timestamp` | string (ISO datetime) | When the action occurred |
| `created_at` | string (ISO datetime) | Creation timestamp |

## Indexes

Firestore automatically indexes each field. For composite queries, create the following composite indexes in the Firebase Console:

| Collection | Fields | Purpose |
|------------|--------|---------|
| `inventory` | `is_low_stock` ASC, `available_quantity` ASC | Low stock items dashboard |
| `inventory` | `expiry_date` ASC | Expiry tracking queries |
| `transactions` | `type` ASC, `created_at` DESC | Filter by transaction type |
| `transactions` | `requester_uid` ASC, `created_at` DESC | User's transaction history |
| `notifications` | `user_uid` ASC, `is_read` ASC, `created_at` DESC | User notifications |

## Service Layer Architecture

All Firestore operations go through service classes in `apps/core/firestore_services.py`:

```
FirestoreService (base)
├── UserService -> users
├── InventoryService -> inventory
├── TransactionService -> transactions
├── SupplierService -> suppliers
├── DepartmentService -> departments
├── DepartmentAllocationService -> department_allocations
├── DepartmentConsumptionService -> department_consumptions
├── ExpiryService -> expiry_records
├── ComplianceService -> compliance
├── NotificationService -> notifications
└── AuditService -> audit_logs
```

Each service provides:
- `get_all()` - List all documents
- `get_by_id(id)` - Get single document
- `get_by_field(field, value)` - Get by field value
- `filter(field, value)` - Filter documents
- `filter_multi(filters)` - Filter by multiple conditions
- `create(data)` - Create document (auto-generates ID)
- `update(id, data)` - Update document
- `delete(id)` - Delete document
- `count()` - Count documents
