// src/pages/chat/ChatPage.tsx
import React, { useState, useEffect, useRef, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchConversations, fetchMessages, sendMessage } from "../../api/chat";
import type { Conversation, Message } from "../../types/chat";
import { useWsStore } from "../../store/wsStore";
import { toast } from "react-hot-toast";
import type { PaginatedResponse } from "../../types/common";

const ChatPage: React.FC = () => {
  const [selectedConversation, setSelectedConversation] = useState<Conversation | null>(null);
  const [messageInput, setMessageInput] = useState("");
  const queryClient = useQueryClient();
  const clearUnread = useWsStore((s) => s.clearUnreadMessages);

  const {
    data: conversations = [],
    isLoading: convLoading,
  } = useQuery<Conversation[]>({
    queryKey: ["chat", "conversations"],
    queryFn: () => fetchConversations(),
  });

  const { data: messagesRes, isLoading: msgLoading } = useQuery<PaginatedResponse<Message>>({
    queryKey: ["chat", "messages", selectedConversation?.id ?? "none"],
    queryFn: async () => {
      if (!selectedConversation) return { items: [], total: 0, page: 1, pages: 1, per_page: 20 };
      return fetchMessages(selectedConversation.id, 1);
    },
    enabled: !!selectedConversation,
  });

  const messages: Message[] = messagesRes?.items ?? [];

  const messagesEndRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (messages.length) messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMutation = useMutation({
    mutationFn: sendMessage,
    onSuccess: () => {
      setMessageInput("");
      queryClient.invalidateQueries({ queryKey: ["chat", "messages", selectedConversation?.id] });
    },
    onError: () => toast.error("Failed to send"),
  });

  const handleSend = (e: FormEvent) => {
    e.preventDefault();
    if (!selectedConversation || !messageInput.trim()) return;
    sendMutation.mutate({ conversation_id: selectedConversation.id, content: messageInput });
  };

  return (
    <div className="flex h-screen">
      <div className="w-1/3 border-r overflow-y-auto">
        <h2 className="p-4 font-bold">Conversations</h2>
        {convLoading && <p className="p-4">Loading…</p>}
        {conversations.length === 0 && !convLoading && <p className="p-4 text-gray-600">No conversations yet.</p>}
        {conversations.map((c) => (
          <button
            key={c.id}
            onClick={() => {
              setSelectedConversation(c);
              clearUnread(c.id);
            }}
            className={`block w-full border-b p-3 text-left hover:bg-gray-50 ${
              selectedConversation?.id === c.id ? "bg-gray-100" : ""
            }`}
          >
            <p className="font-medium">{c.other_user?.name}</p>
            <p className="text-xs text-gray-500">{c.last_message || "No message"}</p>
          </button>
        ))}
      </div>
      <div className="flex flex-col flex-1">
        {selectedConversation ? (
          <>
            <div className="flex-1 overflow-y-auto p-4 space-y-2">
              {msgLoading && <p>Loading messages…</p>}
              {messages.map((m) => (
                <div
                  key={m.id}
                  className={`max-w-xs rounded px-3 py-1 ${
                    m.sender_id === selectedConversation.other_user?.id ? "bg-gray-200" : "bg-primary-600 text-white"
                  }`}
                >
                  {m.content}
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>
            <form onSubmit={handleSend} className="border-t p-3 flex">
              <textarea
                value={messageInput}
                onChange={(e) => setMessageInput(e.target.value)}
                placeholder="Type a message…"
                className="flex-1 rounded border p-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
                rows={1}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    handleSend(e);
                  }
                }}
              />
              <button
                type="submit"
                disabled={sendMutation.isPending}
                className="ml-2 rounded bg-primary-600 px-4 text-white hover:bg-primary-700 disabled:opacity-50"
              >
                Send
              </button>
            </form>
          </>
        ) : (
          <div className="flex flex-1 items-center justify-center text-gray-600">Select a conversation</div>
        )}
      </div>
    </div>
  );
};

export default ChatPage;