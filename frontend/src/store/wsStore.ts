// src/store/wsStore.ts
import { create } from "zustand";
import type { Notification } from "../types/notification";

interface WsState {
  isConnected: boolean;
  unreadNotifications: number;
  unreadMessages: Record<number, number>; // conversationId -> count
  notifications: Notification[];
  typingIndicators: Record<number, boolean>; // conversationId -> isTyping
  setConnected: (val: boolean) => void;
  addNotification: (note: Notification) => void;
  markNotificationsRead: () => void;
  incrementUnreadMessages: (conversationId: number) => void;
  clearUnreadMessages: (conversationId: number) => void;
  setTypingState: (conversationId: number, isTyping: boolean) => void;
}

export const useWsStore = create<WsState>((set, get) => ({
  isConnected: false,
  unreadNotifications: 0,
  unreadMessages: {},
  notifications: [],
  typingIndicators: {},
  setConnected: (val) => set({ isConnected: val }),
  addNotification: (note) =>
    set((state) => ({
      notifications: [note, ...state.notifications.slice(0, 19)],
      unreadNotifications: state.unreadNotifications + 1,
    })),
  markNotificationsRead: () =>
    set({ notifications: [], unreadNotifications: 0 }),
  incrementUnreadMessages: (conversationId) =>
    set((state) => ({
      unreadMessages: {
        ...state.unreadMessages,
        [conversationId]: (state.unreadMessages[conversationId] ?? 0) + 1,
      },
    })),
  clearUnreadMessages: (conversationId) =>
    set((state) => {
      const newObj = { ...state.unreadMessages };
      delete newObj[conversationId];
      return { unreadMessages: newObj };
    }),
  setTypingState: (conversationId, isTyping) =>
    set((state) => ({
      typingIndicators: {
        ...state.typingIndicators,
        [conversationId]: isTyping,
      },
    })),
}));
