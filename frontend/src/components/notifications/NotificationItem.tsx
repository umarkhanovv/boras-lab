// src/components/notifications/NotificationItem.tsx
import React from "react";
import type { Notification } from "../../types/notification";

interface Props {
  notification: Notification;
}

const NotificationItem: React.FC<Props> = ({ notification }) => {
  return (
    <div className="border-b p-3 text-sm hover:bg-gray-50">
      <p className="font-medium">{notification.title}</p>
      <p className="text-gray-600">{notification.message}</p>
      <p className="mt-1 text-xs text-gray-400">
        {new Date(notification.created_at).toLocaleString()}
      </p>
    </div>
  );
};

export default NotificationItem;
