import { useEffect, useState } from "react";
import toast from "react-hot-toast";

import EmptyState from "../components/common/EmptyState";
import Loader from "../components/common/Loader";
import { fetchAuditLogs } from "../services/auditService";

function AuditLogsPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadLogs = async () => {
    setLoading(true);
    try {
      const result = await fetchAuditLogs(200);
      setLogs(result);
    } catch {
      toast.error("Unable to load audit logs");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, []);

  if (loading) {
    return <Loader message="Loading audit logs..." />;
  }

  return (
    <div className="page-stack">
      <section className="page-header-row">
        <div>
          <h1>Audit Logs</h1>
          <p>System-wide history of mutating operations (Create, Update, Delete).</p>
        </div>
        <button type="button" className="outline-button" onClick={loadLogs}>
          Refresh
        </button>
      </section>

      <section className="panel-card">
        {!logs.length ? (
          <EmptyState title="No audit logs" subtitle="No mutating actions recorded yet." />
        ) : (
          <div className="table-responsive">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>User UID</th>
                  <th>Action</th>
                  <th>Resource</th>
                  <th>Details</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log._id}>
                    <td>{new Date(log.createdAt).toLocaleString()}</td>
                    <td>{log.userUid || "-"}</td>
                    <td>
                      <span className={`pill ${log.action === 'DELETE' ? 'danger' : 'success'}`}>
                        {log.action}
                      </span>
                    </td>
                    <td>
                      <div style={{ fontWeight: 600 }}>{log.resourceType}</div>
                      {log.resourceId && (
                        <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
                          ID: {log.resourceId}
                        </div>
                      )}
                    </td>
                    <td>
                      {log.details && Object.keys(log.details).length > 0 ? (
                        <div style={{ fontSize: "0.85rem", display: "flex", flexDirection: "column", gap: "2px" }}>
                          {Object.entries(log.details).map(([key, val]) => (
                            <div key={key}>
                              <span style={{ fontWeight: 600, textTransform: "capitalize", color: "var(--text-muted)" }}>{key}:</span>{" "}
                              <span>{String(val)}</span>
                            </div>
                          ))}
                        </div>
                      ) : (
                        <span style={{ color: "var(--text-muted)", fontSize: "0.85rem" }}>-</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default AuditLogsPage;
