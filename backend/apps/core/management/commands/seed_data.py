from django.core.management.base import BaseCommand
from django.conf import settings
from datetime import date, timedelta
from apps.core.firestore_services import (
    InventoryService, TransactionService, SupplierService,
    DepartmentService, ComplianceService
)


class Command(BaseCommand):
    help = 'Seed Firestore with demo inventory data for development/showcase'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Clear existing data before seeding')

    def handle(self, *args, **options):
        if options['clear']:
            self._clear_data()
        self.stdout.write(self.style.MIGRATE_HEADING('\n  Seeding demo data...\n'))
        self._seed_suppliers()
        self._seed_departments()
        self._seed_inventory()
        self._seed_transactions()
        self._seed_compliance()
        self._print_summary()

    def _clear_data(self):
        self.stdout.write('  Clearing existing data...')
        collections = ['inventory', 'transactions', 'suppliers', 'departments',
                       'department_allocations', 'compliance', 'notifications',
                       'audit_logs', 'expiry_records', 'department_consumptions']
        from apps.core.firestore_client import get_firestore_client
        db = get_firestore_client()
        for coll in collections:
            docs = db.collection(coll).stream()
            for doc in docs:
                doc.reference.delete()
        self.stdout.write(self.style.WARNING('  [OK] Existing data cleared\n'))

    def _seed_suppliers(self):
        suppliers = [
            {'name': 'MedSupply Inc.',          'contact_person': 'John Anderson',   'email': 'john@medsupply.com',       'phone': '+1-800-555-0101', 'address': '123 Medical Ave, New York, NY 10001'},
            {'name': 'Pharma Solutions',         'contact_person': 'Sarah Johnson',   'email': 'sarah@pharma.com',         'phone': '+1-800-555-0102', 'address': '456 Pharma Blvd, Chicago, IL 60601'},
            {'name': 'Hospital Equipment Co.',   'contact_person': 'Mike Williams',   'email': 'mike@hospequip.com',       'phone': '+1-800-555-0103', 'address': '789 Equipment Dr, Houston, TX 77001'},
            {'name': 'Global Medical Supplies',  'contact_person': 'Priya Sharma',    'email': 'priya@globalmed.com',      'phone': '+91-98765-43210', 'address': 'Plot 12, MIDC, Pune 411019'},
            {'name': 'BioTech Reagents Ltd.',    'contact_person': 'David Chen',      'email': 'david@biotechreagents.com','phone': '+1-800-555-0105', 'address': '321 Lab Way, San Diego, CA 92101'},
        ]
        count = 0
        for data in suppliers:
            existing = SupplierService.get_by_field('email', data['email'])
            if not existing:
                SupplierService.create(data)
                count += 1
        self.stdout.write(f'  [OK] Suppliers          : {count} created')

    def _seed_departments(self):
        departments = [
            {'name': 'Cardiology',       'description': 'Heart and cardiovascular care unit',       'contact_info': 'cardio@medcollege.edu'},
            {'name': 'Emergency',        'description': 'Emergency and trauma care department',      'contact_info': 'emergency@medcollege.edu'},
            {'name': 'Laboratory',       'description': 'Pathology and diagnostic laboratory',       'contact_info': 'lab@medcollege.edu'},
            {'name': 'Surgery',          'description': 'General and specialized surgical unit',     'contact_info': 'surgery@medcollege.edu'},
            {'name': 'Pediatrics',       'description': 'Children health and care department',       'contact_info': 'pediatrics@medcollege.edu'},
            {'name': 'ICU',              'description': 'Intensive Care Unit',                       'contact_info': 'icu@medcollege.edu'},
            {'name': 'Pharmacy',         'description': 'In-house pharmacy and drug dispensary',     'contact_info': 'pharmacy@medcollege.edu'},
            {'name': 'Endocrinology',    'description': 'Hormonal and metabolic disorders unit',     'contact_info': 'endo@medcollege.edu'},
        ]
        count = 0
        for data in departments:
            existing = DepartmentService.get_by_field('name', data['name'])
            if not existing:
                DepartmentService.create(data)
                count += 1
        self.stdout.write(f'  [OK] Departments        : {count} created')

    def _seed_inventory(self):
        today = date.today()
        items = [
            {
                'item_code': 'SG-001', 'name': 'Surgical Gloves - Latex',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 1000, 'available_quantity': 1000, 'issued_quantity': 0,
                'minimum_threshold': 100, 'location': 'Store Room 1',
                'manufacturer': '3M Healthcare', 'department': 'Surgery',
                'description': 'Sterile latex surgical gloves, size M/L',
                'expiry_date': (today + timedelta(days=730)).isoformat(),
                'compliance_standards': ['ISO 9001', 'CE Marking'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'SY-005', 'name': 'Syringes - 5ml',
                'category': 'Consumables', 'unit': 'pcs',
                'total_quantity': 500, 'available_quantity': 500, 'issued_quantity': 0,
                'minimum_threshold': 50, 'location': 'Pharmacy Store A',
                'manufacturer': 'BD Medical', 'department': 'General',
                'description': '5ml disposable syringes with 21G needle',
                'expiry_date': (today + timedelta(days=545)).isoformat(),
                'compliance_standards': ['ISO 13485', 'CE Marking'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'SM-N95', 'name': 'Surgical Masks - N95',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 2000, 'available_quantity': 1919, 'issued_quantity': 81,
                'minimum_threshold': 200, 'location': 'Room PP-001',
                'manufacturer': 'Honeywell', 'department': 'General',
                'description': 'N95 respirator masks, NIOSH approved',
                'expiry_date': (today + timedelta(days=365)).isoformat(),
                'compliance_standards': ['FDA 21 CFR', 'CE Marking', 'CDSCO'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'OX-001', 'name': 'Oxygen Cylinders',
                'category': 'Equipment', 'unit': 'cylinders',
                'total_quantity': 20, 'available_quantity': 20, 'issued_quantity': 0,
                'minimum_threshold': 5, 'location': 'ICU Store',
                'manufacturer': 'Linde Medical', 'department': 'ICU',
                'description': 'Medical grade oxygen cylinders, 10L',
                'expiry_date': (today + timedelta(days=1095)).isoformat(),
                'compliance_standards': ['ISO 9001', 'WHO GMP'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'ECG-001', 'name': 'Electrocardiograph Machine',
                'category': 'Equipment', 'unit': 'pcs',
                'total_quantity': 3, 'available_quantity': 3, 'issued_quantity': 0,
                'minimum_threshold': 1, 'location': 'Cardiology Lab',
                'manufacturer': 'GE Healthcare', 'department': 'Cardiology',
                'description': '12-lead ECG machine with touchscreen',
                'expiry_date': (today + timedelta(days=1095)).isoformat(),
                'compliance_standards': ['ISO 13485', 'FDA 21 CFR'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'BP-001', 'name': 'Blood Pressure Cuffs',
                'category': 'Equipment', 'unit': 'pcs',
                'total_quantity': 8, 'available_quantity': 3, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'Room C-101',
                'manufacturer': 'Omron Medical', 'department': 'Cardiology',
                'description': 'Adult BP cuffs for manual sphygmomanometers',
                'is_low_stock': True, 'created_by': 'seed_data',
                'usage_history': [], 'compliance_standards': ['CE Marking'],
            },
            {
                'item_code': 'IV-500', 'name': 'IV Saline Bags 500ml',
                'category': 'Consumables', 'unit': 'bags',
                'total_quantity': 25, 'available_quantity': 4, 'issued_quantity': 21,
                'minimum_threshold': 20, 'location': 'Pharmacy Store A',
                'manufacturer': 'Baxter', 'department': 'ICU',
                'description': 'Normal saline 0.9% IV infusion bags',
                'expiry_date': (today + timedelta(days=90)).isoformat(),
                'compliance_standards': ['WHO GMP', 'FDA 21 CFR'],
                'is_low_stock': True, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'NT-002', 'name': 'Nitrile Gloves (M)',
                'category': 'PPE', 'unit': 'boxes',
                'total_quantity': 10, 'available_quantity': 2, 'issued_quantity': 8,
                'minimum_threshold': 15, 'location': 'Store Room 2',
                'manufacturer': 'Kimberly-Clark', 'department': 'Surgery',
                'description': 'Medium nitrile examination gloves, powder-free',
                'expiry_date': (today + timedelta(days=180)).isoformat(),
                'compliance_standards': ['CE Marking'],
                'is_low_stock': True, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'IN-INS', 'name': 'Insulin Syringes 1ml',
                'category': 'Consumables', 'unit': 'boxes',
                'total_quantity': 12, 'available_quantity': 3, 'issued_quantity': 9,
                'minimum_threshold': 10, 'location': 'Endocrinology Store',
                'manufacturer': 'BD Medical', 'department': 'Endocrinology',
                'description': '1ml insulin syringes with 28G needle',
                'expiry_date': (today + timedelta(days=18)).isoformat(),
                'compliance_standards': ['ISO 13485'],
                'is_low_stock': True, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'RG-TEST', 'name': 'Rapid Test Reagent Kit',
                'category': 'Diagnostics', 'unit': 'kits',
                'total_quantity': 30, 'available_quantity': 18, 'issued_quantity': 12,
                'minimum_threshold': 5, 'location': 'Lab Refrigerator 1',
                'manufacturer': 'Abbott Diagnostics', 'department': 'Laboratory',
                'description': 'Rapid diagnostic reagents for blood panel tests',
                'expiry_date': (today + timedelta(days=7)).isoformat(),
                'compliance_standards': ['ISO 13485', 'FDA 21 CFR'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'AM-250', 'name': 'Amoxicillin 250mg Capsules',
                'category': 'Pharmaceuticals', 'unit': 'strips',
                'total_quantity': 120, 'available_quantity': 100, 'issued_quantity': 20,
                'minimum_threshold': 30, 'location': 'Pharmacy Cabinet B',
                'manufacturer': 'Cipla', 'department': 'Pharmacy',
                'description': 'Antibiotic capsules for bacterial infections',
                'expiry_date': (today + timedelta(days=12)).isoformat(),
                'compliance_standards': ['WHO GMP', 'CDSCO'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'DX-5ML', 'name': 'Dextrose 5% Injection',
                'category': 'Consumables', 'unit': 'vials',
                'total_quantity': 60, 'available_quantity': 55, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'ICU Store',
                'manufacturer': 'Pfizer', 'department': 'ICU',
                'description': 'Dextrose 5% in water for IV administration',
                'expiry_date': (today + timedelta(days=22)).isoformat(),
                'compliance_standards': ['WHO GMP', 'FDA 21 CFR'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'EP-KIT1', 'name': 'Epinephrine Auto-injector',
                'category': 'Emergency', 'unit': 'pcs',
                'total_quantity': 15, 'available_quantity': 15, 'issued_quantity': 0,
                'minimum_threshold': 5, 'location': 'Emergency Cabinet',
                'manufacturer': 'Mylan', 'department': 'Emergency',
                'description': 'Epinephrine 0.3mg auto-injectors for anaphylaxis',
                'expiry_date': (today - timedelta(days=30)).isoformat(),
                'compliance_standards': ['FDA 21 CFR'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
            {
                'item_code': 'HG-TEST', 'name': 'Hemoglobin Test Strips',
                'category': 'Diagnostics', 'unit': 'packs',
                'total_quantity': 40, 'available_quantity': 35, 'issued_quantity': 5,
                'minimum_threshold': 10, 'location': 'Lab Cabinet C',
                'manufacturer': 'Roche Diagnostics', 'department': 'Laboratory',
                'description': 'Test strips for point-of-care hemoglobin testing',
                'expiry_date': (today - timedelta(days=15)).isoformat(),
                'compliance_standards': ['ISO 13485', 'CE Marking'],
                'is_low_stock': False, 'created_by': 'seed_data',
                'usage_history': [],
            },
        ]
        count = 0
        for data in items:
            existing = InventoryService.get_by_field('item_code', data['item_code'])
            if not existing:
                InventoryService.create(data)
                count += 1
        self.stdout.write(f'  [OK] Inventory items    : {count} created')

    def _seed_transactions(self):
        demo_user_uid = 'demo-admin-user'
        tx_data = [
            {'item_code': 'SG-001', 'type': 'ISSUE',   'quantity': 50,  'department': 'Surgery',      'notes': 'Weekly surgical supply', 'status': 'APPROVED'},
            {'item_code': 'SY-005', 'type': 'RESTOCK', 'quantity': 200, 'department': 'General',      'notes': 'Monthly restock from MedSupply Inc.', 'status': 'COMPLETED'},
            {'item_code': 'SM-N95', 'type': 'ISSUE',   'quantity': 81,  'department': 'Emergency',    'notes': 'Emergency department monthly allocation', 'status': 'COMPLETED'},
            {'item_code': 'IV-500', 'type': 'ISSUE',   'quantity': 21,  'department': 'ICU',          'notes': 'ICU weekly saline allocation', 'status': 'COMPLETED'},
            {'item_code': 'AM-250', 'type': 'ISSUE',   'quantity': 20,  'department': 'Pharmacy',     'notes': 'Dispensed to outpatient pharmacy', 'status': 'COMPLETED'},
            {'item_code': 'SG-001', 'type': 'RETURN',  'quantity': 10,  'department': 'Surgery',      'notes': 'Unused stock returned from OR', 'status': 'COMPLETED'},
            {'item_code': 'RG-TEST','type': 'ISSUE',   'quantity': 12,  'department': 'Laboratory',   'notes': 'Lab panel tests batch', 'status': 'APPROVED'},
        ]
        count = 0
        for data in tx_data:
            item = InventoryService.get_by_field('item_code', data['item_code'])
            if item:
                existing_txns = TransactionService.filter_multi([
                    ('item_id', item['id']),
                    ('type', data['type']),
                    ('quantity', data['quantity']),
                ])
                if not existing_txns:
                    TransactionService.create({
                        'item_id': item['id'],
                        'type': data['type'],
                        'quantity': data['quantity'],
                        'department': data.get('department', ''),
                        'requester_uid': demo_user_uid,
                        'requester_name': 'Demo Admin',
                        'notes': data.get('notes', ''),
                        'status': data.get('status', 'PENDING'),
                    })
                    count += 1
        self.stdout.write(f'  [OK] Transactions       : {count} created')

    def _seed_compliance(self):
        records = [
            {'item_code': 'SM-N95',  'standards': ['FDA 21 CFR', 'CE Marking'], 'details': 'Annual FDA audit passed. CE mark renewed.'},
            {'item_code': 'ECG-001', 'standards': ['ISO 13485', 'FDA 21 CFR'],  'details': 'Medical device certification verified.'},
            {'item_code': 'AM-250',  'standards': ['WHO GMP', 'CDSCO'],         'details': 'Batch QC report approved by pharmacy.'},
        ]
        count = 0
        for data in records:
            item = InventoryService.get_by_field('item_code', data['item_code'])
            if item:
                existing = ComplianceService.filter_multi([
                    ('item_id', item['id']),
                ])
                if not existing:
                    ComplianceService.create({
                        'item_id': item['id'],
                        'standards': data['standards'],
                        'details': data['details'],
                        'recorded_by': 'seed_data',
                    })
                    count += 1
        self.stdout.write(f'  [OK] Compliance records : {count} created')

    def _print_summary(self):
        from datetime import date, timedelta
        today = date.today().isoformat()
        items = InventoryService.get_all()
        total = len(items)
        low = sum(1 for i in items if i.get('is_low_stock'))
        expiring = sum(1 for i in items if i.get('expiry_date') and today <= i['expiry_date'] <= (date.today() + timedelta(days=30)).isoformat() and int(i.get('available_quantity', 0)) > 0)
        expired = sum(1 for i in items if i.get('expiry_date') and i['expiry_date'] < today and int(i.get('available_quantity', 0)) > 0)
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('[DONE] Seeding complete!\n'))
        self.stdout.write(f'   Inventory items : {total}  ({low} low stock, {expiring} expiring, {expired} expired)')
        self.stdout.write(f'   Transactions    : {len(TransactionService.get_all())}')
        self.stdout.write(f'   Suppliers       : {len(SupplierService.get_all())}')
        self.stdout.write(f'   Departments     : {len(DepartmentService.get_all())}')
        self.stdout.write('')
        self.stdout.write('   Run the app and log in to see the demo data.')
        self.stdout.write('')
