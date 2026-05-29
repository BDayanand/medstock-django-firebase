import { useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";

import { useAuth } from "../context/AuthContext";

function LoginPage() {
  const navigate = useNavigate();
  const { login, signup } = useAuth();
  const [mode, setMode] = useState("login");
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    email: "",
    password: "",
    displayName: "",
    department: "",
    role: "STAFF",
  });

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSubmitting(true);

    try {
      if (mode === "login") {
        await login(form.email, form.password);
        toast.success("Welcome back");
      } else {
        await signup(form);
        toast.success("Account created successfully");
      }
      navigate("/", { replace: true });
    } catch (error) {
      const message =
        error?.response?.data?.error || error?.message || "Authentication failed";
      toast.error(message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="min-h-screen grid grid-cols-1 lg:grid-cols-[1.15fr_1fr]">
      <div className="relative p-8 lg:p-16 text-white flex flex-col justify-center gap-4 bg-gradient-to-br from-brand/90 to-brand-dark/90 overflow-hidden">
        {/* Background Image with Overlay */}
        <div 
          className="absolute inset-0 -z-10 bg-center bg-cover"
          style={{ backgroundImage: 'url("https://images.unsplash.com/photo-1588776814546-daab30f310ce?auto=format&fit=crop&w=1400&q=80")' }}
        />
        <div className="absolute inset-0 -z-10 bg-brand/60 backdrop-blur-[2px]" />
        
        <h1 className="text-3xl lg:text-5xl font-bold font-heading leading-tight animate-rise">
          Medical College Inventory Management
        </h1>
        <p className="text-white/85 max-w-[40ch] font-body text-lg animate-rise delay-100">
          Manage laboratory equipment, medical supplies, and stock movement with a role-based,
          audit-ready workflow.
        </p>
      </div>

      <div className="bg-white p-8 lg:p-16 flex flex-col justify-center animate-rise">
        <form className="flex flex-col gap-5 max-w-md mx-auto w-full" onSubmit={handleSubmit}>
          <h2 className="text-2xl font-bold font-heading text-text mb-2">
            {mode === "login" ? "Sign In" : "Create Account"}
          </h2>

          {mode === "signup" && (
            <div className="flex flex-col gap-4">
              <label className="flex flex-col gap-1.5 font-semibold text-sm text-text font-body">
                Full Name
                <input
                  required
                  className="w-full p-3 rounded-xl border border-line focus:ring-2 focus:ring-brand/20 focus:border-brand outline-none transition-all"
                  value={form.displayName}
                  onChange={(event) => updateField("displayName", event.target.value)}
                />
              </label>

              <label className="flex flex-col gap-1.5 font-semibold text-sm text-text font-body">
                Department
                <input
                  className="w-full p-3 rounded-xl border border-line focus:ring-2 focus:ring-brand/20 focus:border-brand outline-none transition-all"
                  value={form.department}
                  onChange={(event) => updateField("department", event.target.value)}
                />
              </label>

              <label className="flex flex-col gap-1.5 font-semibold text-sm text-text font-body">
                Preferred Role
                <select 
                  className="w-full p-3 rounded-xl border border-line focus:ring-2 focus:ring-brand/20 focus:border-brand outline-none transition-all bg-white"
                  value={form.role} 
                  onChange={(event) => updateField("role", event.target.value)}
                >
                  <option value="STAFF">Staff</option>
                  <option value="ADMIN">Admin</option>
                </select>
              </label>
            </div>
          )}

          <label className="flex flex-col gap-1.5 font-semibold text-sm text-text font-body">
            Email Address
            <input
              required
              type="email"
              className="w-full p-3 rounded-xl border border-line focus:ring-2 focus:ring-brand/20 focus:border-brand outline-none transition-all"
              value={form.email}
              onChange={(event) => updateField("email", event.target.value)}
            />
          </label>

          <label className="flex flex-col gap-1.5 font-semibold text-sm text-text font-body">
            Password
            <input
              required
              type="password"
              minLength={6}
              className="w-full p-3 rounded-xl border border-line focus:ring-2 focus:ring-brand/20 focus:border-brand outline-none transition-all"
              value={form.password}
              onChange={(event) => updateField("password", event.target.value)}
            />
          </label>

          <button 
            type="submit" 
            className="mt-2 w-full bg-gradient-to-r from-brand to-brand-light text-white p-3.5 rounded-xl font-bold shadow-brand transition-all hover:-translate-y-px disabled:opacity-70 disabled:cursor-not-allowed"
            disabled={submitting}
          >
            {submitting
              ? "Please wait..."
              : mode === "login"
                ? "Sign In"
                : "Create Account"}
          </button>

          <button
            type="button"
            className="text-text-muted text-sm font-medium hover:text-brand transition-colors"
            onClick={() => setMode((current) => (current === "login" ? "signup" : "login"))}
          >
            {mode === "login"
              ? "Need an account? Register"
              : "Already have an account? Sign in"}
          </button>
        </form>
      </div>
    </section>
  );
}

export default LoginPage;
