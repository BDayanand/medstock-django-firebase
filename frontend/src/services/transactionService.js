import apiClient from "./api";

export async function fetchTransactions(params = {}) {
  const response = await apiClient.get("/transactions", { params });
  return response.data.transactions;
}

export async function issueItem(payload) {
  const response = await apiClient.post("/transactions/issue", payload);
  return response.data.transaction;
}

export async function returnItem(payload) {
  const response = await apiClient.post("/transactions/return", payload);
  return response.data.transaction;
}

export async function restockItem(payload) {
  const response = await apiClient.post("/transactions/restock", payload);
  return response.data.transaction;
}
