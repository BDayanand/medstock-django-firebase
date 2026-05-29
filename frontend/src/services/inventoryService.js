import apiClient from "./api";

export async function fetchInventory(params = {}) {
  const response = await apiClient.get("/inventory", { params });
  return response.data.items;
}

export async function fetchItemByCode(itemCode) {
  const response = await apiClient.get(`/inventory/code/${itemCode}`);
  return response.data.item;
}

export async function fetchExpiringItems(days = 30) {
  const response = await apiClient.get("/inventory/expiring", { params: { days } });
  return response.data.items;
}

export async function createInventoryItem(payload) {
  const response = await apiClient.post("/inventory", payload);
  return response.data.item;
}

export async function updateInventoryItem(itemId, payload) {
  const response = await apiClient.put(`/inventory/${itemId}`, payload);
  return response.data.item;
}

export async function deleteInventoryItem(itemId) {
  await apiClient.delete(`/inventory/${itemId}`);
}

export async function downloadInventoryCsv() {
  const response = await apiClient.get("/inventory/export/csv", {
    responseType: "blob",
    validateStatus: (status) => status < 500,
  });
  if (response.status !== 200) {
    // Parse the error blob as text
    const text = await response.data.text();
    let msg = "Export failed";
    try { msg = JSON.parse(text).error || msg; } catch (_) {}
    throw new Error(msg);
  }
  return response.data;
}

export async function downloadInventoryPdf() {
  const response = await apiClient.get("/inventory/export/pdf", {
    responseType: "blob",
    validateStatus: (status) => status < 500,
  });
  if (response.status !== 200) {
    const text = await response.data.text();
    let msg = "Export failed";
    try { msg = JSON.parse(text).error || msg; } catch (_) {}
    throw new Error(msg);
  }
  return response.data;
}
