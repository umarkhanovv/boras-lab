// src/components/auth/ProtectedRoute.tsx
import React from "react";
import { Outlet, Navigate, useLocation } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";

const ProtectedRoute: React.FC = () => {
  const user = useAuthStore((s) => s.user);
  const isLoading = useAuthStore((s) => s.isLoading);
  const location = useLocation();

  if (isLoading) {
    return <div className="flex h-screen items-center justify-center">Loading…</div>;
  }

  if (!user) {
    // Not authenticated, redirect to login preserving intended path
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  // Role‑based guard could be added here later if needed
  return <Outlet />;
};

export default ProtectedRoute;
