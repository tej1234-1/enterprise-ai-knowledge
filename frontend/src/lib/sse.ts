
import {
  API_URL,
  ApiError,
  getToken,
  removeToken,
} from "@/lib/api";

import type {
  ChatRequest,
  ChatResponse,
  StreamCallbacks,
  StreamStatus,
  StreamToken,
  StreamError,
} from "@/types/chat";

interface SSEEvent {
  event: string;
  data: string;
}

function parseEvent(block: string): SSEEvent | null {
  let event = "message";
  const dataLines: string[] = [];

  for (const line of block.split("\n")) {
    if (!line || line.startsWith(":")) {
      continue;
    }

    const colonIndex = line.indexOf(":");

    const field =
      colonIndex === -1
        ? line
        : line.slice(0, colonIndex);

    let value =
      colonIndex === -1
        ? ""
        : line.slice(colonIndex + 1);

    if (value.startsWith(" ")) {
      value = value.slice(1);
    }

    if (field === "event") {
      event = value;
    }

    if (field === "data") {
      dataLines.push(value);
    }
  }

  if (dataLines.length === 0) {
    return null;
  }

  return {
    event,
    data: dataLines.join("\n"),
  };
}

export async function streamConversation(
  conversationId: number,
  request: ChatRequest,
  callbacks: StreamCallbacks,
  signal?: AbortSignal
): Promise<ChatResponse> {
  const token = getToken();

  if (!token) {
    throw new ApiError("Authentication required.", 401);
  }

  const response = await fetch(
    `${API_URL}/conversations/${conversationId}/stream`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
        Accept: "text/event-stream",
      },
      body: JSON.stringify(request),
      signal,
      cache: "no-store",
    }
  );

  if (response.status === 401) {
    removeToken();

    window.dispatchEvent(
      new Event("knowledge-ai:unauthorized")
    );

    throw new ApiError("Your session has expired.", 401);
  }

  if (!response.ok) {
    let message =
      `Chat request failed (${response.status})`;

    try {
      const data = await response.json();

      if (typeof data.detail === "string") {
        message = data.detail;
      }
    } catch {
      // Keep the default message.
    }

    throw new ApiError(message, response.status);
  }

  if (!response.body) {
    throw new Error(
      "Streaming is not supported by this response."
    );
  }

  if (
    !response.headers
      .get("content-type")
      ?.includes("text/event-stream")
  ) {
    throw new Error(
      "The backend did not return an SSE stream."
    );
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");

  let buffer = "";
  let finalResponse: ChatResponse | null = null;

  function handleEvent(block: string) {
    const parsed = parseEvent(block);

    if (!parsed) {
      return;
    }

    switch (parsed.event) {
      case "status": {
        callbacks.onStatus(
          JSON.parse(parsed.data) as StreamStatus
        );
        break;
      }

      case "token": {
        callbacks.onToken(
          JSON.parse(parsed.data) as StreamToken
        );
        break;
      }

      case "done": {
        const data =
          JSON.parse(parsed.data) as ChatResponse;

        if (
          typeof data.answer !== "string" ||
          typeof data.assistant_message_id !== "number" ||
          !Array.isArray(data.sources)
        ) {
          throw new Error("Invalid final chat response.");
        }

        finalResponse = data;
        callbacks.onDone(data);
        break;
      }

      case "error": {
        const data =
          JSON.parse(parsed.data) as StreamError;

        throw new ApiError(
          data.message || "AI generation failed.",
          data.status_code || 500
        );
      }
    }
  }

  function consumeBuffer() {
    // Normalize complete CRLF line endings.
    buffer = buffer.replace(/\r\n/g, "\n");

    let separator = buffer.indexOf("\n\n");

    while (separator !== -1) {
      const block = buffer.slice(0, separator);

      buffer = buffer.slice(separator + 2);

      handleEvent(block);

      if (finalResponse) {
        return;
      }

      separator = buffer.indexOf("\n\n");
    }
  }

  try {
    while (true) {
      const { value, done } = await reader.read();

      if (done) {
        buffer += decoder.decode();
        consumeBuffer();

        if (buffer.trim() && !finalResponse) {
          handleEvent(buffer);
        }

        break;
      }

      buffer += decoder.decode(value, {
        stream: true,
      });

      consumeBuffer();

      if (finalResponse) {
        break;
      }
    }

    if (!finalResponse) {
      throw new Error(
        "The stream ended before a final answer was received."
      );
    }

    return finalResponse;
  } finally {
    try {
      await reader.cancel();
    } catch {
      // The stream may already be closed.
    }

    reader.releaseLock();
  }
}
