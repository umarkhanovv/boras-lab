// src/router.tsx
import { createBrowserRouter, Navigate, RouterProvider, useLocation, Outlet } from "react-router-dom";
import LoginPage from "./pages/auth/LoginPage";
import RegisterPage from "./pages/auth/RegisterPage";
import DashboardPage from "./pages/dashboard/DashboardPage";
import ProjectsPage from "./pages/projects/ProjectsPage";
import ProjectDetailPage from "./pages/projects/ProjectDetailPage";
import MyProjectsPage from "./pages/projects/MyProjectsPage";
import CreateProjectPage from "./pages/projects/CreateProjectPage";
import MyApplicationsPage from "./pages/applications/MyApplicationsPage";
import ChatPage from "./pages/chat/ChatPage";
import NotFoundPage from "./pages/NotFoundPage";
import { useAuthStore } from "./store/authStore";

const ProtectedRoute = () => {
  const user = useAuthStore((s) => s.user);
  const isLoading = useAuthStore((s) => s.isLoading);
  const location = useLocation();

  if (isLoading) return <div className="flex h-screen items-center justify-center">Loading…</div>;
  if (!user) return <Navigate to="/login" state={{ from: location }} replace />;
  return <Outlet />;
};

export const router = createBrowserRouter([
  { path: "/", element: <Navigate to="/login" replace /> },
  { path: "/login", element: <LoginPage /> },
  { path: "/register", element: <RegisterPage /> },
  {
    element: <ProtectedRoute />,
    children: [
      { path: "/dashboard", element: <DashboardPage /> },
      { path: "/projects", element: <ProjectsPage /> },
      { path: "/projects/:id", element: <ProjectDetailPage /> },
      { path: "/my-projects", element: <MyProjectsPage /> },
      { path: "/projects/new", element: <CreateProjectPage /> },
      { path: "/applications", element: <MyApplicationsPage /> },
      { path: "/chat", element: <ChatPage /> },
      { path: "/chat/:convId", element: <ChatPage /> },
    ],
  },
  { path: "*", element: <NotFoundPage /> },
]);

// eslint-disable-next-line
export default function Router() {
  return <RouterProvider router={router} />;
}