import { useEffect, useMemo, useState } from "react";
import toast from "react-hot-toast";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

import Loader from "../components/common/Loader";
import Modal from "../components/common/Modal";
import { useAuth } from "../context/AuthContext";
import { fetchInventory } from "../services/inventoryService";
import {
  fetchTransactions,
  issueItem,
  returnItem,
} from "../services/transactionService";
import { departmentService } from "../services/medicalService";
import { formatDate } from "../utils/formatters";

const DONUT_COLORS = {
  ISSUE:   "#3b82f6",
  RETURN:  "#10b981",
  RESTOCK: "#f59e0b",
};

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  const { name, value } = payload[0];
  return (
    <div style={{
      background: "var(--card-bg, #fff)",
      border: "1px solid var(--border, #ddd)",
      borderRadius: "8px",
      padding: "8px 14px",
      fontSize: "0.85rem",
      boxShadow: "0 4px 12px rgba(0,0,0,0.12)",
    }}>
      <strong>{name}</strong>: {value} transaction{value !== 1 ? "s" : ""}
    </div>
  );
};

function TransactionsPage() {
  const { profile } = useAuth();
  const [inventory, setInventory] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [selectedTx, setSelectedTx] = useState(null);
  const [deptOpen, setDeptOpen] = useState(false);

  // Month selector for chart — default to current month (YYYY-MM)
  const [selectedMonth, setSelectedMonth] = useState(() => {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
  });

  const [form, setForm] = useState({
    itemId: "",
    quantity: 1,
    recipientName: "",
    department: "",
    notes: "",
  });

  const loadData = async () => {
    setLoading(true);
    try {
      const [items, transactionsData, deptsRes] = await Promise.all([
        fetchInventory(),
        fetchTransactions(),
        departmentService.listDepartments(),
      ]);
      setInventory(items);
      setTransactions(transactionsData.filter((tx) => tx.type !== "REQUEST"));
      const deptsData = deptsRes.data;
      setDepartments(
        Array.isArray(deptsData)
          ? deptsData
          : deptsData.results || deptsData.departments || []
      );
      if (!form.itemId && items[0]?._id) {
        setForm((current) => ({ ...current, itemId: items[0]._id }));
      }
    } catch {
      toast.error("Failed to load transactions");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const runAction = async (action) => {
    setBusy(true);
    try {
      await action();
      await loadData();
    } catch (error) {
      toast.error(error?.response?.data?.error || "Request failed");
    } finally {
      setBusy(false);
    }
  };

  const actionPayload = {
    itemId: form.itemId,
    quantity: Number(form.quantity),
    recipientName: form.recipientName,
    department: form.department,
    notes: form.notes,
  };

  const filteredDepts = departments.filter((d) =>
    d.name.toLowerCase().includes((form.department || "").toLowerCase())
  );

  // Filter transactions to the selected month
  const monthTx = useMemo(() => {
    return transactions.filter((tx) => {
      const d = tx.created_at || tx.createdAt || "";
      return d.startsWith(selectedMonth);
    });
  }, [transactions, selectedMonth]);

  // Month label e.g. "May 2026"
  const monthLabel = useMemo(() => {
    const [y, m] = selectedMonth.split("-");
    return new Date(Number(y), Number(m) - 1, 1).toLocaleString("default", { month: "long", year: "numeric" });
  }, [selectedMonth]);

  // Navigate months
  const changeMonth = (delta) => {
    const [y, m] = selectedMonth.split("-").map(Number);
    const d = new Date(y, m - 1 + delta, 1);
    setSelectedMonth(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`);
  };

  // Build donut data from month-filtered transactions
  const txCounts = useMemo(() =>
    monthTx.reduce((acc, tx) => {
      acc[tx.type] = (acc[tx.type] || 0) + 1;
      return acc;
    }, {})
  , [monthTx]);
  const donutData = Object.entries(txCounts)
    .filter(([type]) => ["ISSUE", "RETURN", "RESTOCK"].includes(type))
    .map(([type, count]) => ({ name: type, value: count }));
  const totalTx = donutData.reduce((s, d) => s + d.value, 0);

  if (loading) {
    return <Loader message="Loading transaction module..." />;
  }

  return (
    <div className="page-stack">
      <section className="page-header-row">
        <div>
          <h1>Transactions</h1>
          <p>Issue and return inventory items with full traceability.</p>
        </div>
      </section>

      <section className="panel-grid">
        <article className="panel-card">
          <h3>Issue or Return Item</h3>

          <div className="form-grid">
            <label>
              Item
              <select value={form.itemId} onChange={(event) => updateField("itemId", event.target.value)}>
                {inventory.map((item) => (
                  <option key={item._id} value={item._id}>
                    {item.name} ({item.itemCode})
                  </option>
                ))}
              </select>
            </label>

            <label>
              Quantity
              <input
                type="number"
                min="1"
                value={form.quantity}
                onChange={(event) => updateField("quantity", event.target.value)}
              />
            </label>

            <label>
              Recipient Name
              <input
                value={form.recipientName}
                onChange={(event) => updateField("recipientName", event.target.value)}
                placeholder="Student / lab / department"
              />
            </label>

            {/* Department combobox — arrow opens list, typing filters, custom text allowed */}
            <label>
              Department
              <div style={{ position: "relative" }}>
                <input
                  value={form.department}
                  onChange={(event) => {
                    updateField("department", event.target.value);
                    setDeptOpen(true);
                  }}
                  onFocus={() => setDeptOpen(true)}
                  onBlur={() => setTimeout(() => setDeptOpen(false), 160)}
                  placeholder="Select or type department name"
                  style={{ width: "100%", paddingRight: "2.5rem" }}
                />
                {/* Arrow toggle button */}
                <button
                  type="button"
                  tabIndex={-1}
                  onMouseDown={(e) => {
                    e.preventDefault();
                    setDeptOpen((o) => !o);
                  }}
                  style={{
                    position: "absolute",
                    right: "1px",
                    top: "50%",
                    transform: "translateY(-50%)",
                    width: "2.2rem",
                    height: "calc(100% - 2px)",
                    background: "transparent",
                    border: "none",
                    borderLeft: "1px solid var(--border, #ddd)",
                    cursor: "pointer",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: "0.7rem",
                    color: "var(--text-secondary, #666)",
                    borderRadius: "0 5px 5px 0",
                  }}
                  aria-label="Toggle department list"
                >
                  {deptOpen ? "▲" : "▼"}
                </button>

                {/* Dropdown */}
                {deptOpen && (
                  <ul
                    style={{
                      position: "absolute",
                      top: "calc(100% + 4px)",
                      left: 0,
                      right: 0,
                      zIndex: 1000,
                      background: "var(--card-bg, #fff)",
                      border: "1px solid var(--border, #ddd)",
                      borderRadius: "8px",
                      padding: "4px 0",
                      margin: 0,
                      boxShadow: "0 8px 28px rgba(0,0,0,0.18)",
                      maxHeight: "220px",
                      overflowY: "auto",
                      listStyle: "none",
                    }}
                  >
                    {filteredDepts.length > 0 ? (
                      filteredDepts.map((dept) => (
                        <li
                          key={dept.id}
                          onMouseDown={(e) => {
                            e.preventDefault();
                            updateField("department", dept.name);
                            setDeptOpen(false);
                          }}
                          style={{
                            padding: "10px 14px",
                            cursor: "pointer",
                            fontSize: "0.9rem",
                            borderBottom: "1px solid var(--border, #f0f0f0)",
                          }}
                          onMouseEnter={(e) =>
                            (e.currentTarget.style.background = "var(--hover-bg, #f0f5ff)")
                          }
                          onMouseLeave={(e) =>
                            (e.currentTarget.style.background = "transparent")
                          }
                        >
                          {dept.name}
                        </li>
                      ))
                    ) : (
                      <li style={{
                        padding: "10px 14px",
                        color: "var(--text-secondary, #888)",
                        fontSize: "0.85rem",
                        fontStyle: "italic",
                      }}>
                        No match — custom name will be saved
                      </li>
                    )}
                  </ul>
                )}
              </div>
            </label>

            <label>
              Notes
              <textarea rows="3" value={form.notes} onChange={(event) => updateField("notes", event.target.value)} />
            </label>
          </div>

          <div className="button-row">
            <button
              type="button"
              className="primary-button"
              disabled={busy}
              onClick={() =>
                runAction(async () => {
                  await issueItem(actionPayload);
                  toast.success("Item issued successfully");
                })
              }
            >
              Issue Item
            </button>

            <button
              type="button"
              className="outline-button"
              disabled={busy}
              onClick={() =>
                runAction(async () => {
                  await returnItem(actionPayload);
                  toast.success("Item returned successfully");
                })
              }
            >
              Return Item
            </button>
          </div>
        </article>

        {/* Donut chart — monthly transaction breakdown */}
        <article className="panel-card" style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>

          {/* Month navigator */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "8px" }}>
            <h3 style={{ margin: 0 }}>Transaction Breakdown</h3>
            <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
              <button
                type="button"
                onClick={() => changeMonth(-1)}
                style={{ background: "none", border: "1px solid var(--border,#ddd)", borderRadius: "6px", width: "28px", height: "28px", cursor: "pointer", fontSize: "0.85rem", display: "flex", alignItems: "center", justifyContent: "center" }}
                title="Previous month"
              >◀</button>
              <input
                type="month"
                value={selectedMonth}
                max={new Date().toISOString().slice(0, 7)}
                onChange={(e) => setSelectedMonth(e.target.value)}
                style={{ fontSize: "0.82rem", padding: "3px 7px", borderRadius: "6px", border: "1px solid var(--border,#ddd)", background: "transparent", cursor: "pointer" }}
              />
              <button
                type="button"
                onClick={() => changeMonth(1)}
                disabled={selectedMonth >= new Date().toISOString().slice(0, 7)}
                style={{ background: "none", border: "1px solid var(--border,#ddd)", borderRadius: "6px", width: "28px", height: "28px", cursor: "pointer", fontSize: "0.85rem", display: "flex", alignItems: "center", justifyContent: "center", opacity: selectedMonth >= new Date().toISOString().slice(0, 7) ? 0.35 : 1 }}
                title="Next month"
              >▶</button>
            </div>
          </div>

          {/* Month label + count */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <span style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>{monthLabel}</span>
            <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", fontWeight: 500 }}>
              {monthTx.length} transaction{monthTx.length !== 1 ? "s" : ""}
            </span>
          </div>

          {donutData.length === 0 ? (
            <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem", textAlign: "center", padding: "2rem 0" }}>
              No transactions in {monthLabel}.
            </p>
          ) : (
            <>
              <div style={{ position: "relative", width: "100%", height: 240 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={donutData}
                      cx="50%"
                      cy="50%"
                      innerRadius={68}
                      outerRadius={100}
                      paddingAngle={3}
                      dataKey="value"
                    >
                      {donutData.map((entry) => (
                        <Cell key={entry.name} fill={DONUT_COLORS[entry.name] || "#8b5cf6"} stroke="transparent" />
                      ))}
                    </Pie>
                    <Tooltip content={<CustomTooltip />} />
                    <Legend formatter={(value) => <span style={{ fontSize: "0.82rem", fontWeight: 500 }}>{value}</span>} />
                  </PieChart>
                </ResponsiveContainer>
                {/* Center label */}
                <div style={{ position: "absolute", top: "43%", left: "50%", transform: "translate(-50%, -50%)", textAlign: "center", pointerEvents: "none" }}>
                  <div style={{ fontSize: "1.9rem", fontWeight: 700, lineHeight: 1 }}>{totalTx}</div>
                  <div style={{ fontSize: "0.7rem", color: "var(--text-secondary)", marginTop: "4px", textTransform: "uppercase", letterSpacing: "0.05em" }}>Total</div>
                </div>
              </div>

              {/* Stat row */}
              <div style={{ display: "flex", gap: "1rem", flexWrap: "wrap", justifyContent: "center", paddingBottom: "0.25rem" }}>
                {donutData.map((d) => (
                  <div key={d.name} style={{ textAlign: "center", minWidth: "65px" }}>
                    <div style={{ width: 10, height: 10, borderRadius: "50%", background: DONUT_COLORS[d.name], margin: "0 auto 4px" }} />
                    <div style={{ fontSize: "1.3rem", fontWeight: 700 }}>{d.value}</div>
                    <div style={{ fontSize: "0.7rem", color: "var(--text-secondary)", textTransform: "uppercase" }}>{d.name}</div>
                  </div>
                ))}
              </div>
            </>
          )}
        </article>
      </section>

      <section className="panel-card">
        <h3>Transaction History</h3>
        <div className="table-scroll">
          <table className="data-table">
            <thead>
              <tr>
                <th>Type</th>
                <th>Status</th>
                <th>Item Name</th>
                <th>Quantity</th>
                <th>Department</th>
                <th>Date</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {transactions.length === 0 ? (
                <tr>
                  <td colSpan="7" style={{ textAlign: "center", color: "var(--text-secondary)", padding: "2rem" }}>
                    No transactions yet.
                  </td>
                </tr>
              ) : (
                transactions.map((transaction) => (
                  <tr key={transaction._id}>
                    <td>{transaction.type}</td>
                    <td>{transaction.status}</td>
                    <td>
                      <div style={{ fontWeight: 600 }}>{transaction.itemName}</div>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-secondary)" }}>{transaction.itemCode}</div>
                    </td>
                    <td>{transaction.quantity}</td>
                    <td>{transaction.department || "-"}</td>
                    <td>{formatDate(transaction.createdAt)}</td>
                    <td>
                      {transaction.notes ? (
                        <button
                          type="button"
                          className="ghost-button"
                          style={{ padding: "4px 8px", fontSize: "0.8rem" }}
                          onClick={() => setSelectedTx(transaction)}
                        >
                          View Info
                        </button>
                      ) : (
                        <span style={{ color: "var(--text-secondary)", fontSize: "0.8rem" }}>-</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>

      <Modal
        title="Transaction Details"
        open={!!selectedTx}
        onClose={() => setSelectedTx(null)}
      >
        {selectedTx && (
          <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
            <p><strong>Type:</strong> {selectedTx.type}</p>
            <p><strong>Quantity:</strong> {selectedTx.quantity}</p>
            <p><strong>Requester:</strong> {selectedTx.requesterName || selectedTx.requesterUid}</p>
            <div style={{ padding: "12px", background: "rgba(255,255,255,0.05)", borderRadius: "8px" }}>
              <strong style={{ display: "block", marginBottom: "8px" }}>Notes:</strong>
              <p style={{ whiteSpace: "pre-wrap", margin: 0 }}>{selectedTx.notes}</p>
            </div>
            <div className="button-row">
              <button className="primary-button" onClick={() => setSelectedTx(null)}>Close</button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

export default TransactionsPage;
