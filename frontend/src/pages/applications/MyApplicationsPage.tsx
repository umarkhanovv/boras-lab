// src/pages/applications/MyApplicationsPage.tsx
import React from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchMyApplications } from "../../api/applications";
import type { Application } from "../../types/application";

const MyApplicationsPage: React.FC = () => {
  const {
    data = { items: [] as Application[], total: 0, page: 1, per_page: 20, pages: 0 },
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: ["applications"],
    queryFn: () => fetchMyApplications(),
  });

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">Loading…</div>
    );
  }

  if (isError) {
    return (
      <div className="p-8 text-red-600">
        Error loading applications: {(error as Error)?.message}
      </div>
    );
  }

  return (
    <div className="p-8">
      <h1 className="mb-4 text-2xl font-bold">My Applications</h1>
      {data.items.length === 0 && <div className="text-gray-600">You have not applied to any projects yet.</div>}
      {data.items.length > 0 && (
        <ul className="space-y-4">
          {data.items.map((app: Application) => (
            <li key={app.id} className="rounded border border-gray-100 bg-white p-4 shadow-sm">
              <h2 className="text-lg font-medium text-primary-600">{app.project.title}</h2>
              <p className="mt-1 text-sm text-gray-600">Status: {app.status}</p>
              <p className="mt-1 text-sm text-gray-600">Applied on: {new Date(app.created_at).toLocaleDateString()}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};

export default MyApplicationsPage;
