// src/api/projects.ts
import api from "./axios";
import type { PaginatedResponse } from "../types/common";
import type { Project } from "../types/project";

interface ProjectListParams {
  page?: number;
  per_page?: number;
  search?: string;
  // owner filter for owner's view
  owner_me?: boolean;
}

export const fetchProjects = async (
  params: ProjectListParams = {}
): Promise<PaginatedResponse<Project>> => {
  const response = await api.get<PaginatedResponse<Project>>("/projects", { params });
  return response.data;
};

export const fetchProjectById = async (id: string | number): Promise<Project> => {
  const response = await api.get<Project>(`/projects/${id}`);
  return response.data;
};

export const fetchMyProjects = async (
  params: { page?: number; per_page?: number } = {}
): Promise<PaginatedResponse<Project>> => {
  // Assuming backend supports owner_me filter
  const response = await api.get<PaginatedResponse<Project>>("/projects", {
    params: { ...params, owner_me: true },
  });
  return response.data;
};

export const createProject = async (payload: {
  title: string;
  description: string;
  tech_stack: string[];
  team_size: number;
  duration_weeks: number;
}) => {
  return api.post<Project>("/projects", payload);
};

export const deleteProject = async (id: number | string) => {
  return api.delete(`/projects/${id}`);
};
