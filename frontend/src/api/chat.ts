// src/api/chat.ts
import api from "./axios";
import type { PaginatedResponse } from "../types/common";
import type { Conversation, Message } from "../types/chat";

export const fetchConversations = async (): Promise<Conversation[]> => {
  return api
    .get<Conversation[]>("/chat/conversations")
    .then((res) => res.data);
};

export const fetchMessages = async (
  conversationId: number,
  page: number = 1
): Promise<PaginatedResponse<Message>> => {
  return api
    .get<PaginatedResponse<Message>>(`/chat/conversations/${conversationId}/messages`, {
      params: { page },
    })
    .then((res) => res.data);
};

export const sendMessage = async (payload: {
  conversation_id: number;
  content: string;
}) => {
  return api.post("/chat/messages", payload);
};

export const createConversation = async (userId: number) => {
  return api.post<{ conversation: Conversation }>("/chat/conversations", {
    user_id: userId,
  });
};
