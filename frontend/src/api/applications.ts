// src/api/applications.ts
import api from "./axios";
import type { PaginatedResponse } from "../types/common";
import type { Application } from "../types/application";

export const applyToProject = async (payload: {
  projectId: string | number;
  coverLetter: string;
}) => {
  const { projectId, coverLetter } = payload;
  return api.post<{ application: Application }>("/applications", {
    project_id: projectId,
    cover_letter: coverLetter,
  });
};

export const fetchMyApplications = async (
  params: { page?: number; per_page?: number } = {}
): Promise<PaginatedResponse<Application>> => {
  return api
    .get<PaginatedResponse<Application>>("/applications", { params })
    .then((res) => res.data);
};
