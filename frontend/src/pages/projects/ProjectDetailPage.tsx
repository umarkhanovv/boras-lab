// src/pages/projects/ProjectDetailPage.tsx
import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchProjectById } from "../../api/projects";
import { applyToProject } from "../../api/applications";
import { queryKeys } from "../../utils/queryKeys";
import { toast } from "react-hot-toast";
import type { Project } from "../../types/project";

const ProjectDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [isModalOpen, setModalOpen] = useState(false);
  const [coverLetter, setCoverLetter] = useState("");
  const queryClient = useQueryClient();

  const {
    data: project = {} as Project,
    isLoading,
    isError,
    error,
  } = useQuery({
    queryKey: queryKeys.projects.detail(id ?? ""),
    queryFn: () => fetchProjectById(id ?? ""),
    enabled: !!id,
  });

  const applyMutation = useMutation({
    mutationFn: applyToProject,
    onSuccess: () => {
      toast.success("Application submitted");
      setModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ["applications"] });
    },
    onError: (e: any) => {
      toast.error(e.response?.data?.message || "Failed to apply");
    },
  });

  const handleApply = () => setModalOpen(true);

  const submitApplication = () => {
    applyMutation.mutate({ projectId: project.id, coverLetter });
  };

  if (isLoading) {
    return (
      <div className="flex h-screen items-center justify-center">Loading…</div>
    );
  }

  if (isError) {
    return (
      <div className="p-8 text-red-600">
        Error loading project: {(error as Error)?.message}
      </div>
    );
  }

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold text-primary-600">{project.title}</h1>
      <p className="mt-2 text-gray-700">{project.description}</p>
      <div className="mt-4">
        <h2 className="text-xl font-semibold">Owner</h2>
        <p>{(project.owner as any)?.name}</p>
      </div>
      <div className="mt-4">
        <h2 className="text-xl font-semibold">Tech Stack</h2>
        <div className="flex flex-wrap gap-2">
          {(project.tech_stack ?? []).map((tech: string) => (
            <span
              key={tech}
              className="rounded bg-primary-100 px-2 py-0.5 text-primary-800 text-sm"
            >
              {tech}
            </span>
          ))}
        </div>
      </div>
      <div className="mt-4">
        <h2 className="text-xl font-semibold">Details</h2>
        <ul className="list-disc pl-5">
          <li>Team size: {project.team_size ?? "-"}</li>
          <li>Duration: {project.duration_weeks ?? "-"} weeks</li>
          <li>Deadline: {project.deadline ? new Date(project.deadline).toLocaleDateString() : "-"}</li>
          <li>Status: {project.status}</li>
        </ul>
      </div>
      <button
        onClick={handleApply}
        className="mt-6 rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700"
      >
        Apply
      </button>

      {/* Apply Modal */}
      {isModalOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-30"
          onClick={() => setModalOpen(false)}
        >
          <div
            className="max-w-lg rounded bg-white p-6 shadow-lg"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 className="mb-4 text-xl font-semibold">Apply to Project</h2>
            <textarea
              placeholder="Cover letter (optional)"
              value={coverLetter}
              onChange={(e) => setCoverLetter(e.target.value)}
              className="w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
              rows={6}
            />
            <button
              onClick={submitApplication}
              disabled={applyMutation.isPending}
              className="mt-4 rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700 disabled:opacity-50"
            >
              Submit
            </button>
            <button
              onClick={() => setModalOpen(false)}
              className="mt-2 rounded bg-gray-200 px-4 py-2 hover:bg-gray-300"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ProjectDetailPage;
