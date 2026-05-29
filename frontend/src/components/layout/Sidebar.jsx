import { NavLink } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

const navItems = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/inventory", label: "Inventory" },
  { to: "/suppliers", label: "Suppliers" },
  { to: "/transactions", label: "Transactions" },
  { to: "/notifications", label: "Notifications" },
  { to: "/expiry", label: "Expiry & Wastage" },
  { to: "/departments", label: "Departments" },
  { to: "/compliance", label: "Compliance" },
  { to: "/audit", label: "Audit Logs" },
];

function Sidebar({ open, onClose }) {
  const { isAdmin } = useAuth();

  const visibleItems = navItems.filter((item) => {
    if (item.to === "/audit" && !isAdmin) return false;
    return true;
  });

  return (
    <aside
      className={`fixed lg:sticky top-0 z-[100] h-screen w-[280px] flex flex-col gap-5 p-6 text-white transition-all duration-300 bg-gradient-to-br from-[#0f4952] via-brand to-[#19434a] 
      ${open ? "left-0 shadow-[0_0_40px_rgba(0,0,0,0.3)]" : "-left-full lg:left-0"}`}
    >
      <div className="mb-2">
        <h2 className="m-0 text-2xl font-bold font-heading">MedStock</h2>
        <p className="mt-1.5 text-sm text-white/75 font-body">Medical College IMS</p>
      </div>

      <nav className="flex flex-col gap-2">
        {visibleItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `p-3 rounded-xl border border-transparent transition-colors font-body ${
                isActive
                  ? "bg-white/15 border-white/30"
                  : "hover:bg-white/10 hover:border-white/20"
              }`
            }
            onClick={onClose}
          >
            {item.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}

export default Sidebar;
