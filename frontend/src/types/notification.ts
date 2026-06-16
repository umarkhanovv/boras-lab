// src/types/notification.ts
export type NotificationType = "PROJECT" | "APPLICATION" | "CHAT";

export interface Notification {
  id: number;
  type: NotificationType;
  title: string;
  message: string;
  related_entity_id?: number;
  read: boolean;
  created_at: string;
}
