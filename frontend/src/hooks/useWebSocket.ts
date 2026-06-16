// src/hooks/useWebSocket.ts
import { useEffect, useCallback } from "react";
import { useAuthStore } from "../store/authStore";
import { useWsStore } from "../store/wsStore";
import { toast } from "react-hot-toast";
import { queryClient } from "../main";

const WS_URL = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/ws";

export const useWebSocket = () => {
  const user = useAuthStore((s) => s.user);
  const token = useAuthStore((s) => s.accessToken);
  const setConnected = useWsStore((s) => s.setConnected);
  const addNotification = useWsStore((s) => s.addNotification);
  const incrementUnreadMessages = useWsStore((s) => s.incrementUnreadMessages);
  const setTypingState = useWsStore((s) => s.setTypingState);
  const isConnected = useWsStore((s) => s.isConnected);

  useEffect(() => {
    if (!user || !token) return;

    const ws = new WebSocket(`${WS_URL}/${user.id}?token=${token}`);

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);

    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data);
      if (data.type === "notification") {
        const note = data.payload;
        addNotification(note);
        toast(note.title || "New notification");
      }
      if (data.type === "new_message") {
        const { conversationId } = data.payload;
        incrementUnreadMessages(conversationId);
        queryClient.invalidateQueries({ queryKey: ["chat", String(conversationId)] });
      }
      if (data.type === "typing") {
        const { conversationId, isTyping } = data.payload;
        setTypingState(conversationId, isTyping);
      }
    };

    return () => {
      ws.close();
      setConnected(false);
    };
  }, [user, token]);

  return { isConnected };
};