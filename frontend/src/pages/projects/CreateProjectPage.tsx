// src/pages/projects/CreateProjectPage.tsx
import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createProject } from "../../api/projects";
import { toast } from "react-hot-toast";

const CreateProjectPage: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [techStack, setTechStack] = useState(""); // comma separated
  const [teamSize, setTeamSize] = useState(1);
  const [duration, setDuration] = useState(1);

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: () => {
      toast.success("Project created");
      queryClient.invalidateQueries({ queryKey: ["my-projects"] });
      navigate("/my-projects");
    },
    onError: (e: any) => {
      toast.error(e.response?.data?.message || "Failed to create project");
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const techArray = techStack.split(",").map((t) => t.trim()).filter(Boolean);
    createMutation.mutate({
      title,
      description,
      tech_stack: techArray,
      team_size: Number(teamSize),
      duration_weeks: Number(duration),
    });
  };

  return (
    <div className="p-8">
      <h1 className="mb-4 text-2xl font-bold">Create New Project</h1>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium">Title</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium">Description</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            rows={4}
            required
          />
        </div>
        <div>
          <label className="block text-sm font-medium">Tech Stack (comma separated)</label>
          <input
            type="text"
            value={techStack}
            onChange={(e) => setTechStack(e.target.value)}
            className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
        <div className="flex space-x-4">
          <div className="flex-1">
            <label className="block text-sm font-medium">Team Size</label>
            <input
              type="number"
              min={1}
              value={teamSize}
              onChange={(e) => setTeamSize(Number(e.target.value))}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm font-medium">Duration (weeks)</label>
            <input
              type="number"
              min={1}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="mt-1 w-full rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
        </div>
        <button
          type="submit"
          disabled={createMutation.isPending}
          className="rounded bg-primary-600 px-4 py-2 text-white hover:bg-primary-700 disabled:opacity-50"
        >
          Create Project
        </button>
      </form>
    </div>
  );
};

export default CreateProjectPage;
