import apiClient from './api';

// ─── Expiry Service ────────────────────────────────────────
export const expiryService = {
  getAlerts: () => apiClient.get('/expiry/alerts'),
  getExpiring: (days = 30) => apiClient.get(`/expiry/expiring?days=${days}`),
  getExpired: () => apiClient.get('/expiry/expired'),
  recordWastage: (itemId, quantity, reason) =>
    apiClient.post('/expiry/wastage', { itemId, quantity, reason }),
  getWastageRecords: (itemId = null, startDate = null, endDate = null) => {
    const params = new URLSearchParams();
    if (itemId)    params.append('itemId', itemId);
    if (startDate) params.append('startDate', startDate);
    if (endDate)   params.append('endDate', endDate);
    const qs = params.toString();
    return apiClient.get(`/expiry/wastage${qs ? '?' + qs : ''}`);
  },
  getWastageSummary: () => apiClient.get('/expiry/wastage/summary'),
};

// ─── Department Service ────────────────────────────────────
export const departmentService = {
  createDepartment: (name, description = '', contactInfo = '') =>
    apiClient.post('/departments', { name, description, contactInfo }),
  listDepartments: () => apiClient.get('/departments'),
  getDepartment: (deptId) => apiClient.get(`/departments/${deptId}`),
  allocateItems: (deptId, itemId, quantity) =>
    apiClient.post(`/departments/${deptId}/allocate`, { itemId, quantity }),
  getDepartmentAllocations: (deptId) =>
    apiClient.get(`/departments/${deptId}/allocations`),
  recordUsage: (allocationId, usedQuantity) =>
    apiClient.post(`/departments/allocations/${allocationId}/usage`, { usedQuantity }),
  getDepartmentConsumption: (deptId, startDate = null, endDate = null) => {
    const params = new URLSearchParams();
    if (startDate) params.append('startDate', startDate);
    if (endDate)   params.append('endDate', endDate);
    const qs = params.toString();
    return apiClient.get(`/departments/${deptId}/consumption${qs ? '?' + qs : ''}`);
  },
  getDepartmentSummary: (deptId) => apiClient.get(`/departments/${deptId}/summary`),
  getItemAllocations: (itemId) =>
    apiClient.get(`/departments/allocations/item/${itemId}`),
};

// ─── Compliance Service ────────────────────────────────────
export const complianceService = {
  getStandards: () => apiClient.get('/compliance/standards'),

  getSummary: () => apiClient.get('/compliance/summary'),

  getNonCompliant: () => apiClient.get('/compliance/non-compliant'),

  getAuditLog: (startDate = null, endDate = null) => {
    const params = new URLSearchParams();
    if (startDate) params.append('startDate', startDate);
    if (endDate)   params.append('endDate', endDate);
    const qs = params.toString();
    return apiClient.get(`/compliance/audit-log${qs ? '?' + qs : ''}`);
  },

  // standard is a string like "ISO 13485"
  getReport: (standard = null) => {
    const qs = standard ? `?standard=${encodeURIComponent(standard)}` : '';
    return apiClient.get(`/compliance/report${qs}`);
  },

  getItemCompliance: (itemId) => apiClient.get(`/compliance/items/${itemId}`),

  addItemCompliance: (itemId, standards, details = '') =>
    apiClient.post(`/compliance/items/${itemId}`, { standards, details }),
};
