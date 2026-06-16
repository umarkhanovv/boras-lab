// src/api/notifications.ts
import api from "./axios";
import type { PaginatedResponse } from "../types/common";
import type { Notification } from "../types/notification";

export const fetchNotifications = async (
  params: { page?: number; per_page?: number } = {}
): Promise<PaginatedResponse<Notification>> => {
  return api
    .get<PaginatedResponse<Notification>>("/notifications", { params })
    .then((res) => res.data);
};

export const markAsRead = async (id: number) => {
  return api.patch(`/notifications/${id}/read`);
};

export const markAllAsRead = async () => {
  return api.post("/notifications/read-all");
};

export const fetchUnreadCount = async () => {
  return api.get<{ count: number }>("/notifications/unread").then((res) => res.data);
};
