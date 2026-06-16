// src/types/chat.ts
export interface Conversation {
  id: number;
  title: string;
  other_user: {
    id: number;
    name: string;
    email: string;
  };
  last_message?: string;
  updated_at: string;
  unread_count?: number;
}

export interface Message {
  id: number;
  conversationId: number;
  content: string;
  sender_id: number;
  created_at: string;
}

export interface ChatState {
  activeConversationId: number | null;
  conversations: Conversation[];
  messagesCache: Record<number, Message[]>; // conversationId -> messages
  typingIndicators: Record<number, boolean>;
  setActiveConversation: (id: number | null) => void;
  addConversation: (c: Conversation) => void;
  setConversations: (list: Conversation[]) => void;
  addMessage: (msg: Message) => void;
  setMessages: (conversationId: number, messages: Message[]) => void;
}

export interface SendMessageDTO {
  conversation_id: number;
  content: string;
}
