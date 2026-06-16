// src/pages/dashboard/DashboardPage.tsx
import React from "react";
import { useAuthStore } from "../../store/authStore";

const DashboardPage: React.FC = () => {
  const user = useAuthStore((s) => s.user);

  if (!user) return <div>Loading…</div>;

  if (user.role === "OWNER") {
    return (
      <div className="p-8">
        <h1 className="mb-4 text-2xl font-bold">Owner Dashboard</h1>
        <p>Welcome, {user.email}. Manage your projects.</p>
        <a href="/projects" className="mt-4 inline-block text-primary-600 underline">
          View My Projects
        </a>
      </div>
    );
  }

  // Student dashboard
  return (
    <div className="p-8">
      <h1 className="mb-4 text-2xl font-bold">Student Dashboard</h1>
      <p>Welcome, {user.email}. Browse and apply to projects.</p>
      <a href="/projects" className="mt-4 inline-block text-primary-600 underline">
        Browse Projects
      </a>
    </div>
  );
};

export default DashboardPage;
