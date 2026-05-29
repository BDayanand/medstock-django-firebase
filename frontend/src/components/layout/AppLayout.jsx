import { Outlet } from "react-router-dom";
import { useState } from "react";

import Header from "./Header";
import Sidebar from "./Sidebar";

function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-[280px_1fr] font-body bg-surface-bg">
      {/* Sidebar Overlay for Mobile */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/40 backdrop-blur-[4px] z-[90] lg:hidden animate-fadeIn" 
          onClick={() => setSidebarOpen(false)} 
        />
      )}

      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="flex flex-col min-w-0">
        <Header onMenuClick={() => setSidebarOpen((state) => !state)} />
        <main className="p-5 lg:p-6 min-h-0">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default AppLayout;
