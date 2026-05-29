import { Navigate, Route, Routes } from "react-router-dom";

import ProtectedRoute from "./components/common/ProtectedRoute";
import AppLayout from "./components/layout/AppLayout";
import AuditLogsPage from "./pages/AuditLogsPage";
import DashboardPage from "./pages/DashboardPage";
import InventoryPage from "./pages/InventoryPage";
import LoginPage from "./pages/LoginPage";
import NotificationsPage from "./pages/NotificationsPage";
import SuppliersPage from "./pages/SuppliersPage";
import TransactionsPage from "./pages/TransactionsPage";
import ExpiryManagementPage from "./pages/ExpiryManagementPage";
import DepartmentAllocationPage from "./pages/DepartmentAllocationPage";
import ComplianceManagementPage from "./pages/ComplianceManagementPage";
import { useAuth } from "./context/AuthContext";
import Loader from "./components/common/Loader";

function App() {
  const { user, loading } = useAuth();

  // Show a spinner while Firebase auth state is being determined
  if (loading) {
    return <Loader fullscreen message="Loading..." />;
  }

  return (
    <Routes>
      {/* Public routes — redirect to dashboard if already logged in */}
      <Route
        path="/login"
        element={user ? <Navigate to="/dashboard" replace /> : <LoginPage />}
      />

      {/* Protected routes */}
      <Route
        element={
          <ProtectedRoute>
            <AppLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/inventory" element={<InventoryPage />} />
        <Route path="/suppliers" element={<SuppliersPage />} />
        <Route path="/transactions" element={<TransactionsPage />} />
        <Route path="/notifications" element={<NotificationsPage />} />
        <Route
          path="/audit"
          element={
            <ProtectedRoute allowedRoles={["ADMIN"]}>
              <AuditLogsPage />
            </ProtectedRoute>
          }
        />
        <Route path="/expiry" element={<ExpiryManagementPage />} />
        <Route path="/departments" element={<DepartmentAllocationPage />} />
        <Route path="/compliance" element={<ComplianceManagementPage />} />
      </Route>

      {/* Default: redirect root and unknown paths based on auth state */}
      <Route
        path="/"
        element={<Navigate to={user ? "/dashboard" : "/login"} replace />}
      />
      <Route
        path="*"
        element={<Navigate to={user ? "/dashboard" : "/login"} replace />}
      />
    </Routes>
  );
}

export default App;
