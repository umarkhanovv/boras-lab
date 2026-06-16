// src/components/notifications/NotificationBell.tsx
import React, { useState } from "react";
import { Bell } from "lucide-react";
import { useWsStore } from "../../store/wsStore";
import { useQuery } from "@tanstack/react-query";
import { fetchNotifications } from "../../api/notifications";
import NotificationItem from "./NotificationItem";
import type { Notification } from "../../types/notification";
import type { PaginatedResponse } from "../../types/common";

const NotificationBell: React.FC = () => {
  const [open, setOpen] = useState(false);
  const unreadNotifications = useWsStore((s) => s.unreadNotifications);
  const notifications = useWsStore((s) => s.notifications);
  const markNotificationsRead = useWsStore((s) => s.markNotificationsRead);

  const { data } = useQuery<PaginatedResponse<Notification>>({
    queryKey: ["notifications"],
    queryFn: () => fetchNotifications(),
  });

  const allNotifications: Notification[] =
    notifications.length > 0 ? notifications : data?.items ?? [];

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        className="relative rounded p-2 hover:bg-gray-100"
      >
        <Bell className="h-5 w-5" />
        {unreadNotifications > 0 && (
          <span className="absolute -top-1 -right-1 flex h-5 w-5 items-center justify-center rounded-full bg-red-500 text-xs text-white">
            {unreadNotifications}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-80 rounded border border-gray-200 bg-white shadow-lg">
          <div className="flex items-center justify-between border-b p-2">
            <h3 className="font-medium">Notifications</h3>
            <button
              onClick={() => markNotificationsRead()}
              className="text-sm text-primary-600 hover:underline"
            >
              Mark all read
            </button>
          </div>
          <div className="max-h-96 overflow-y-auto">
            {allNotifications.length === 0 && (
              <div className="p-4 text-sm text-gray-600">No notifications</div>
            )}
            {allNotifications.map((n) => (
              <NotificationItem key={n.id} notification={n} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default NotificationBell;