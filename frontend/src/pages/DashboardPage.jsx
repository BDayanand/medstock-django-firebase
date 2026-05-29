import { useEffect, useState } from "react";
import toast from "react-hot-toast";

import StatCard from "../components/charts/StatCard";
import UsageChart from "../components/charts/UsageChart";
import Loader from "../components/common/Loader";
import { fetchCategoryBreakdown, fetchLowStock, fetchMetrics, fetchMonthlyUsage } from "../services/dashboardService";
import { fetchExpiringItems } from "../services/inventoryService";

function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [metrics, setMetrics] = useState(null);
  const [categoryData, setCategoryData] = useState([]);
  const [usageData, setUsageData] = useState([]);
  const [lowStockItems, setLowStockItems] = useState([]);
  const [expiringItems, setExpiringItems] = useState([]);

  const loadDashboard = async () => {
    setLoading(true);

    // Use allSettled so one failed endpoint doesn't break the whole dashboard
    const [metricsRes, categoryRes, usageRes, lowStockRes, expiringRes] =
      await Promise.allSettled([
        fetchMetrics(),
        fetchCategoryBreakdown(),
        fetchMonthlyUsage(),
        fetchLowStock(),
        fetchExpiringItems(30),
      ]);

    if (metricsRes.status === "fulfilled") setMetrics(metricsRes.value);
    else toast.error("Could not load metrics");

    if (categoryRes.status === "fulfilled") setCategoryData(categoryRes.value || []);
    if (usageRes.status === "fulfilled") setUsageData(usageRes.value || []);
    if (lowStockRes.status === "fulfilled") setLowStockItems(lowStockRes.value || []);
    if (expiringRes.status === "fulfilled") setExpiringItems(expiringRes.value || []);

    setLoading(false);
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return <Loader message="Loading dashboard..." />;
  }

  return (
    <div className="flex flex-col gap-6 animate-rise">
      <section className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold font-heading text-text">Dashboard</h1>
          <p className="text-text-muted font-body mt-1">Live inventory insights and stock intelligence.</p>
        </div>
        <button 
          type="button" 
          className="bg-white text-brand border border-brand px-5 py-2.5 rounded-xl font-semibold transition-transform hover:-translate-y-px" 
          onClick={loadDashboard}
        >
          Refresh
        </button>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Items" value={metrics?.totalItems || 0} hint="Distinct inventory records" />
        <StatCard label="Available Units" value={metrics?.availableUnits || 0} hint="Ready for issuance" />
        <StatCard label="Issued Units" value={metrics?.issuedUnits || 0} hint="Currently in use" />
        <StatCard
          label="Low Stock Alerts"
          value={metrics?.lowStockCount || 0}
          hint="Requires replenishment"
          className="bg-orange-50 border-orange-100"
        />
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <UsageChart data={usageData} />

        <article className="bg-surface border border-line rounded-[18px] p-5 shadow-card">
          <h3 className="text-lg font-bold font-heading mb-4">Category Distribution</h3>
          <div className="flex flex-col gap-3">
            {categoryData.map((item) => (
              <div key={item.category} className="flex items-center justify-between p-3.5 border border-line rounded-xl bg-white transition-colors hover:bg-surface-bg/50">
                <strong className="font-heading text-text">{item.category}</strong>
                <span className="text-sm font-body text-text-muted">
                  {item.availableUnits}/{item.totalUnits} units
                </span>
              </div>
            ))}
            {!categoryData.length && <p className="text-text-muted italic">No category data found.</p>}
          </div>
        </article>
      </section>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <section className="bg-surface border border-line rounded-[18px] p-5 shadow-card">
          <h3 className="text-lg font-bold font-heading mb-4">Low Stock Items</h3>
          <div className="flex flex-col gap-3">
            {lowStockItems.map((item) => (
              <div key={item._id} className="flex items-center justify-between p-3.5 border border-line rounded-xl bg-white">
                <div>
                  <strong className="block font-heading text-text">{item.name}</strong>
                  <p className="text-xs text-text-muted font-body mt-0.5">
                    {item.itemCode} · {item.location || "—"}
                  </p>
                </div>
                <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-danger/10 text-danger border border-danger/20">
                  {item.availableQuantity} left (min {item.minimumThreshold})
                </span>
              </div>
            ))}
            {!lowStockItems.length && <p className="text-text-muted italic">All items are above threshold.</p>}
          </div>
        </section>

        <section className="bg-surface border border-line rounded-[18px] p-5 shadow-card">
          <h3 className="text-lg font-bold font-heading mb-4">Expiring Soon (Next 30 Days)</h3>
          <div className="flex flex-col gap-3">
            {expiringItems.map((item) => (
              <div key={item._id} className="flex items-center justify-between p-3.5 border border-line rounded-xl bg-white">
                <div>
                  <strong className="block font-heading text-text">{item.name}</strong>
                  <p className="text-xs text-text-muted font-body mt-0.5">
                    {item.itemCode} · {item.location || "—"}
                  </p>
                </div>
                <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-brandAlt/10 text-[#c2780e] border border-brandAlt/20">
                  Exp: {item.expiryDate ? item.expiryDate.split("T")[0] : "Unknown"}
                </span>
              </div>
            ))}
            {!expiringItems.length && <p className="text-text-muted italic">No items expiring in the next 30 days.</p>}
          </div>
        </section>
      </div>
    </div>
  );
}

export default DashboardPage;
