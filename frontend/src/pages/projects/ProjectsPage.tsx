// src/pages/projects/ProjectsPage.tsx
import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchProjects } from "../../api/projects";
import { queryKeys } from "../../utils/queryKeys";
import ProjectCard from "../../components/projects/ProjectCard";
import type { Project } from "../../types/project";
import type { PaginatedResponse } from "../../types/common";

const PAGE_SIZE = 20;

const ProjectsPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");

  const {
    data = { items: [] as Project[], total: 0, page: 1, per_page: PAGE_SIZE, pages: 0 },
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: queryKeys.projects.list({ page, per_page: PAGE_SIZE, search }),
    queryFn: () => fetchProjects({ page, per_page: PAGE_SIZE, search }),
    placeholderData: (previousData) => previousData,
  });

  const totalPages = Math.ceil(data.total / PAGE_SIZE);

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">Loading…</div>
    );
  }

  if (isError) {
    return (
      <div className="p-8 text-red-600">
        Error loading projects: {(error as Error)?.message}
      </div>
    );
  }

  return (
    <div className="p-8">
      <h1 className="mb-4 text-2xl font-bold">Projects</h1>
      <div className="mb-4 flex gap-2">
        <input
          type="text"
          placeholder="Search…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="rounded border border-gray-300 px-3 py-1 focus:outline-none focus:ring-2 focus:ring-primary-500"
        />
        <button
          onClick={() => setPage(1)}
          className="rounded bg-primary-600 px-3 py-1 text-white hover:bg-primary-700"
        >
          Search
        </button>
      </div>

      {data.items.length === 0 && <div className="text-gray-600">No projects found.</div>}

      {data.items.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {data.items.map((project: Project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <div className="mt-6 flex items-center justify-center space-x-4">
          <button
            onClick={() => setPage((old) => Math.max(old - 1, 1))}
            disabled={page === 1}
            className="rounded border px-3 py-1 disabled:opacity-50"
          >
            Previous
          </button>
          <span>
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage((old) => Math.min(old + 1, totalPages))}
            disabled={page === totalPages}
            className="rounded border px-3 py-1 disabled:opacity-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
};

export default ProjectsPage;
