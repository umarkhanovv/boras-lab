import React, { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { useAuthStore } from "./store/authStore";
import Router from "./router";
import { Toaster } from "react-hot-toast";
import { useWebSocket } from "./hooks/useWebSocket";

const App: React.FC = () => {
  const initAuth = useAuthStore((s) => s.initAuth);
  const isLoading = useAuthStore((s) => s.isLoading);
  const user = useAuthStore((s) => s.user);
  const location = useLocation();

  // 🧠 Only run auth check on protected routes
  const isPublicRoute = ["/login", "/register", "/"].includes(location.pathname);

  useEffect(() => {
    if (!isPublicRoute) {
      initAuth();
    }
  }, [initAuth, isPublicRoute]);

  // Show loader only when on a protected route and still loading
  if (isLoading && !isPublicRoute) {
    return <div className="flex h-screen items-center justify-center">Loading…</div>;
  }

  return (
    <>
      <Toaster position="top-center" />
      <Router />
    </>
  );
};

export default App;