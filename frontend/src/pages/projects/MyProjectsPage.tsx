// src/pages/projects/MyProjectsPage.tsx
import React from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchMyProjects, deleteProject } from "../../api/projects";
import type { Project } from "../../types/project";
import { useNavigate } from "react-router-dom";
import { toast } from "react-hot-toast";

const PAGE_SIZE = 20;

const MyProjectsPage: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const {
    data = { items: [] as Project[], total: 0, page: 1, per_page: PAGE_SIZE, pages: 0 },
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: ["my-projects"],
    queryFn: () => fetchMyProjects({ page: 1, per_page: PAGE_SIZE }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => deleteProject(id),
    onSuccess: () => {
      toast.success("Project deleted");
      queryClient.invalidateQueries({ queryKey: ["my-projects"] });
    },
    onError: (e: any) => {
      toast.error(e.response?.data?.message || "Delete failed");
    },
  });

  const handleDelete = (id: number) => {
    if (window.confirm("Delete this project?")) {
      deleteMutation.mutate(id);
    }
  };

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">Loading…</div>
    );
  }

  if (isError) {
    return (
      <div className="p-8 text-red-600">Error: {(error as Error)?.message}</div>
    );
  }

  return (
    <div className="p-8">
      <h1 className="mb-4 text-2xl font-bold">My Projects</h1>
      <button
        onClick={() => navigate("/projects/new")}
        className="mb-4 rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700"
      >
        Create New Project
      </button>
      {data.items.length === 0 && <div>No projects found.</div>}
      {data.items.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {data.items.map((project: Project) => (
            <div
              key={project.id}
              className="rounded border border-gray-100 bg-white p-4 shadow-sm"
            >
              <h3 className="text-lg font-medium text-primary-600">{project.title}</h3>
              <p className="mt-1 text-sm text-gray-600">Status: {project.status}</p>
              <div className="mt-2 flex gap-2">
                <button
                  onClick={() => navigate(`/projects/${project.id}/edit`)}
                  className="rounded bg-gray-200 px-2 py-1 text-sm hover:bg-gray-300"
                >
                  Edit
                </button>
                <button
                  onClick={() => handleDelete(project.id)}
                  className="rounded bg-red-500 px-2 py-1 text-sm text-white hover:bg-red-600"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default MyProjectsPage;
