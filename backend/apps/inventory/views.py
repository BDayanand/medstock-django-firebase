import csv
import io
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes as perm_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.http import HttpResponse
from datetime import datetime, timezone, timedelta
from apps.inventory.serializers import InventoryItemSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.core.firestore_services import InventoryService, AuditService


class InventoryViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        search = request.query_params.get('search', '').strip()
        category = request.query_params.get('category', '').strip()
        location = request.query_params.get('location', '').strip()
        low_stock = request.query_params.get('lowStock', 'false').lower() == 'true'

        items = InventoryService.get_all(order_by='updated_at')

        if search:
            items = InventoryService.search(search)
        if category:
            items = [i for i in items if i.get('category') == category]
        if location:
            items = [i for i in items if i.get('location') == location]
        if low_stock:
            items = [i for i in items if i.get('is_low_stock')]

        serializer = InventoryItemSerializer(items, many=True)
        return Response({'items': serializer.data})

    @action(detail=False, methods=['get'], url_path='expiring')
    def expiring(self, request):
        days = int(request.query_params.get('days', 30))
        today = datetime.now(timezone.utc).date().isoformat()
        cutoff = (datetime.now(timezone.utc).date() + timedelta(days=days)).isoformat()
        items = InventoryService.get_expiring(today, cutoff)
        serializer = InventoryItemSerializer(items, many=True)
        return Response({'items': serializer.data})

    @action(detail=False, methods=['get'], url_path='code/(?P<code>[^/.]+)', permission_classes=[IsAdminOrStaff])
    def by_code(self, request, code=None):
        item = InventoryService.get_by_item_code(code)
        if not item:
            return Response({'error': 'Item not found'}, status=404)
        return Response({'item': InventoryItemSerializer(item).data})

    @action(detail=False, methods=['get'], url_path='export/csv', permission_classes=[IsAdminOrStaff])
    def export_csv(self, request):
        items = InventoryService.get_all(order_by='item_code')
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Item Code', 'Name', 'Category', 'Location', 'Unit',
            'Total Qty', 'Available Qty', 'Issued Qty', 'Min Threshold',
            'Low Stock', 'Expiry Date', 'Manufacturer', 'Department'
        ])
        for item in items:
            writer.writerow([
                item.get('item_code', ''), item.get('name', ''), item.get('category', ''),
                item.get('location', ''), item.get('unit', ''),
                item.get('total_quantity', 0), item.get('available_quantity', 0),
                item.get('issued_quantity', 0), item.get('minimum_threshold', 0),
                'Yes' if item.get('is_low_stock') else 'No',
                item.get('expiry_date', ''), item.get('manufacturer', ''),
                item.get('department', '')
            ])
        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="inventory-report.csv"'
        return response

    @action(detail=False, methods=['get'], url_path='export/pdf', permission_classes=[IsAdminOrStaff])
    def export_pdf(self, request):
        items = InventoryService.get_all(order_by='item_code')
        rows = ''.join(
            f'<tr><td>{i.get("item_code", "")}</td><td>{i.get("name", "")}</td>'
            f'<td>{i.get("category", "")}</td>'
            f'<td>{i.get("available_quantity", 0)}</td><td>{i.get("total_quantity", 0)}</td>'
            f'<td>{"⚠ Low" if i.get("is_low_stock") else "OK"}</td></tr>'
            for i in items
        )
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M')
        html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
        <title>Inventory Report</title>
        <style>body{{font-family:Arial,sans-serif;margin:20px}}
        table{{width:100%;border-collapse:collapse}}
        th,td{{border:1px solid #ccc;padding:6px 10px;text-align:left}}
        th{{background:#2563eb;color:#fff}}h1{{color:#1e3a5f}}</style></head>
        <body><h1>Medical College — Inventory Report</h1>
        <p>Generated: {now_str}</p>
        <table><thead><tr><th>Code</th><th>Name</th><th>Category</th>
        <th>Available</th><th>Total</th><th>Status</th></tr></thead>
        <tbody>{rows}</tbody></table></body></html>"""
        response = HttpResponse(html, content_type='text/html')
        response['Content-Disposition'] = 'attachment; filename="inventory-report.html"'
        return response

    def retrieve(self, request, *args, **kwargs):
        item = InventoryService.get_by_id(kwargs.get('pk'))
        if not item:
            return Response({'error': 'Item not found'}, status=404)
        return Response({'item': InventoryItemSerializer(item).data})

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        mapped = {
            'name': data.get('name', ''),
            'item_code': data.get('itemCode', data.get('item_code', '')),
            'category': data.get('category', ''),
            'location': data.get('location', ''),
            'unit': data.get('unit', 'units'),
            'description': data.get('description', ''),
            'manufacturer': data.get('manufacturer', ''),
            'supplier_id': data.get('supplierId', data.get('supplier_id', '')),
            'department': data.get('department', ''),
            'barcode': data.get('barcode', ''),
            'expiry_date': data.get('expiryDate', data.get('expiry_date')) or None,
            'total_quantity': int(data.get('quantity', data.get('totalQuantity', 0))),
            'available_quantity': int(data.get('quantity', data.get('availableQuantity', 0))),
            'minimum_threshold': int(data.get('minimumThreshold', data.get('minimum_threshold', 10))),
            'compliance_standards': data.get('complianceStandards', []),
            'created_by': request.user.uid,
        }
        mapped['issued_quantity'] = 0
        mapped['is_low_stock'] = mapped['available_quantity'] <= mapped['minimum_threshold']

        item = InventoryService.create(mapped)
        AuditService.log(request.user.uid, 'CREATE', 'InventoryItem', item['id'], {'name': item.get('name')})
        return Response(
            {'item': InventoryItemSerializer(item).data, 'message': 'Item created successfully'},
            status=status.HTTP_201_CREATED
        )

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        instance = InventoryService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Item not found'}, status=404)

        data = request.data
        fields = {
            'name': data.get('name', instance.get('name')),
            'item_code': data.get('itemCode', data.get('item_code', instance.get('item_code'))),
            'category': data.get('category', instance.get('category')),
            'location': data.get('location', instance.get('location')),
            'unit': data.get('unit', instance.get('unit')),
            'description': data.get('description', instance.get('description')),
            'manufacturer': data.get('manufacturer', instance.get('manufacturer')),
            'supplier_id': data.get('supplierId', data.get('supplier_id', instance.get('supplier_id'))),
            'department': data.get('department', instance.get('department')),
            'barcode': data.get('barcode', instance.get('barcode')),
            'expiry_date': data.get('expiryDate', data.get('expiry_date', instance.get('expiry_date'))) or None,
            'minimum_threshold': int(data.get('minimumThreshold', data.get('minimum_threshold', instance.get('minimum_threshold', 10)))),
            'compliance_standards': data.get('complianceStandards', instance.get('compliance_standards', [])),
            'updated_by': request.user.uid,
        }
        if 'totalQuantity' in data or 'total_quantity' in data:
            old_total = int(instance.get('total_quantity', 0))
            new_total = int(data.get('totalQuantity', data.get('total_quantity', old_total)))
            delta = new_total - old_total
            fields['total_quantity'] = new_total
            fields['available_quantity'] = int(instance.get('available_quantity', 0)) + delta
        fields['is_low_stock'] = int(fields.get('available_quantity', int(instance.get('available_quantity', 0)))) <= int(fields.get('minimum_threshold', 10))

        InventoryService.update(instance['id'], fields)
        updated_instance = InventoryService.get_by_id(instance['id'])
        AuditService.log(request.user.uid, 'UPDATE', 'InventoryItem', instance['id'], {'name': updated_instance.get('name')})
        return Response({'item': InventoryItemSerializer(updated_instance).data, 'message': 'Item updated successfully'})

    def destroy(self, request, *args, **kwargs):
        instance = InventoryService.get_by_id(kwargs.get('pk'))
        if not instance:
            return Response({'error': 'Item not found'}, status=404)
        AuditService.log(request.user.uid, 'DELETE', 'InventoryItem', instance['id'], {'name': instance.get('name')})
        InventoryService.delete(instance['id'])
        return Response({'message': 'Item deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@perm_classes([IsAdminOrStaff])
def export_csv_view(request):
    items = InventoryService.get_all(order_by='item_code')
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Item Code', 'Name', 'Category', 'Location', 'Unit',
        'Total Qty', 'Available Qty', 'Issued Qty', 'Min Threshold',
        'Low Stock', 'Expiry Date', 'Manufacturer', 'Department'
    ])
    for item in items:
        writer.writerow([
            item.get('item_code', ''), item.get('name', ''), item.get('category', ''),
            item.get('location', ''), item.get('unit', ''),
            item.get('total_quantity', 0), item.get('available_quantity', 0),
            item.get('issued_quantity', 0), item.get('minimum_threshold', 0),
            'Yes' if item.get('is_low_stock') else 'No',
            item.get('expiry_date', ''), item.get('manufacturer', ''),
            item.get('department', '')
        ])
    response = HttpResponse(output.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inventory-report.csv"'
    return response


@api_view(['GET'])
@perm_classes([IsAdminOrStaff])
def export_pdf_view(request):
    import datetime as dt
    items = InventoryService.get_all(order_by='item_code')
    rows = ''.join(
        '<tr>'
        f'<td>{i.get("item_code", "")}</td><td>{i.get("name", "")}</td>'
        f'<td>{i.get("category", "")}</td><td>{i.get("location", "")}</td>'
        f'<td>{i.get("available_quantity", 0)}</td><td>{i.get("total_quantity", 0)}</td>'
        f'<td style="color:{"#dc2626" if i.get("is_low_stock") else "#16a34a"};">'
        f'{"⚠ Low Stock" if i.get("is_low_stock") else "Healthy"}</td>'
        '</tr>'
        for i in items
    )
    now_str = dt.datetime.now().strftime('%Y-%m-%d %H:%M')
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Inventory Report — Medical College</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 30px; color: #111; }}
  h1 {{ color: #1e3a5f; }} p {{ color: #555; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
  th {{ background: #1e3a5f; color: #fff; padding: 8px 12px; text-align: left; }}
  td {{ border: 1px solid #ddd; padding: 7px 12px; }}
  tr:nth-child(even) {{ background: #f9f9f9; }}
</style></head>
<body>
  <h1>Medical College — Inventory Report</h1>
  <p>Generated: {now_str} &nbsp;|&nbsp; Total items: {len(items)}</p>
  <table>
    <thead><tr>
      <th>Code</th><th>Name</th><th>Category</th><th>Location</th>
      <th>Available</th><th>Total</th><th>Status</th>
    </tr></thead>
    <tbody>{rows}</tbody>
  </table>
</body></html>"""
    response = HttpResponse(html, content_type='text/html; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="inventory-report.html"'
    return response
