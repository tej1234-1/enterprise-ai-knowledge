
import { apiFetch } from "@/lib/api";

import type {
  Conversation,
  ConversationListResponse,
  ChatMessage,
  MessageListResponse,
} from "@/types/chat";

export async function listConversations() {
  const conversations: Conversation[] = [];
  const limit = 100;
  let skip = 0;

  while (true) {
    const response =
      await apiFetch<ConversationListResponse>(
        `/conversations?skip=${skip}&limit=${limit}`
      );

    conversations.push(...response.conversations);

    skip += response.conversations.length;

    if (
      skip >= response.total ||
      response.conversations.length === 0
    ) {
      break;
    }
  }

  return conversations;
}

export async function createConversation(
  title = "New conversation"
) {
  return apiFetch<Conversation>(
    "/conversations",
    {
      method: "POST",
      body: JSON.stringify({ title }),
    }
  );
}

export async function renameConversation(
  conversationId: number,
  title: string
) {
  return apiFetch<Conversation>(
    `/conversations/${conversationId}`,
    {
      method: "PATCH",
      body: JSON.stringify({ title }),
    }
  );
}

export async function deleteConversation(
  conversationId: number
) {
  return apiFetch<{
    message: string;
    conversation_id: number;
  }>(
    `/conversations/${conversationId}`,
    {
      method: "DELETE",
    }
  );
}

export async function listMessages(
  conversationId: number
) {
  const messages: ChatMessage[] = [];
  const limit = 100;
  let skip = 0;

  while (true) {
    const response =
      await apiFetch<MessageListResponse>(
        `/conversations/${conversationId}/messages` +
        `?skip=${skip}&limit=${limit}`
      );

    messages.push(...response.messages);

    skip += response.messages.length;

    if (
      skip >= response.total ||
      response.messages.length === 0
    ) {
      break;
    }
  }

  return messages;
}
