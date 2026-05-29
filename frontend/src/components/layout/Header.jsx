import { useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

function Header({ onMenuClick }) {
  const navigate = useNavigate();
  const { profile, logout } = useAuth();

  const handleLogout = async () => {
    await logout();
    navigate("/login", { replace: true });
  };

  return (
    <header className="sticky top-0 z-50 flex items-center justify-between px-5 py-3.5 bg-surface-bg/90 backdrop-blur-md border-bottom border-line border-b">
      <button
        type="button"
        className="lg:hidden flex items-center justify-center bg-brand text-white rounded-xl px-3.5 py-2 font-body font-medium"
        onClick={onMenuClick}
      >
        Menu
      </button>

      <div className="flex items-center gap-4 ml-auto">
        <div className="text-right">
          <strong className="block text-text font-heading text-sm sm:text-base">
            {profile?.displayName || profile?.email || "User"}
          </strong>
          <p className="text-xs sm:text-sm text-text-muted font-body">
            {profile?.role || "-"}
          </p>
        </div>
        <button
          type="button"
          className="bg-white text-brand border border-brand px-4 py-2.5 rounded-xl font-body font-semibold transition-transform hover:-translate-y-px"
          onClick={handleLogout}
        >
          Sign Out
        </button>
      </div>
    </header>
  );
}

export default Header;
