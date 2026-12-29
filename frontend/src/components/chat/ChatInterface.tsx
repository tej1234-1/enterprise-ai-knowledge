"use client";

import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
} from "react";

import {
  BrainCircuit,
  ArrowUp,
  Square,
  Sparkles,
  FileText,
  BookOpen,
  ListChecks,
  AlertCircle,
  LoaderCircle,
  PanelLeft,
  X,
  Files,
  ShieldCheck,
  Cpu,
} from "lucide-react";

import ChatMessage from "@/components/chat/ChatMessage";
import ConversationList from "@/components/chat/ConversationList";

import {
  listConversations,
  createConversation,
  renameConversation,
  deleteConversation,
  listMessages,
} from "@/lib/chat";

import { streamConversation } from "@/lib/sse";
import { loadManagedDocuments } from "@/lib/documents";

import type {
  Conversation,
  ChatMessage as ChatMessageType,
  ChatResponse,
} from "@/types/chat";

import type {
  ManagedDocument,
} from "@/types/documents";

const suggestions = [
  {
    icon: FileText,
    title: "Summarize documents",
    question:
      "Summarize the important information in the available documents.",
  },
  {
    icon: ListChecks,
    title: "Extract key points",
    question:
      "What are the key points discussed in the documents?",
  },
  {
    icon: BookOpen,
    title: "Explain a concept",
    question:
      "Explain the main concepts in the available documents.",
  },
  {
    icon: Sparkles,
    title: "Find information",
    question:
      "What important facts are available in the knowledge base?",
  },
];

function getErrorMessage(error: unknown) {
  return error instanceof Error
    ? error.message
    : "An unexpected error occurred.";
}

function createTemporaryMessage(
  id: number,
  conversationId: number,
  role: "user" | "assistant",
  content: string
): ChatMessageType {
  return {
    id,
    conversation_id: conversationId,
    role,
    content,
    sources: [],
    response_metadata: {},
    created_at: new Date().toISOString(),
  };
}

function createFinalMessages(
  response: ChatResponse
): ChatMessageType[] {
  const {
    question,
    answer,
    sources,
    user_message_id,
    assistant_message_id,
    conversation_id,
    ...metadata
  } = response;

  return [
    {
      id: user_message_id,
      conversation_id,
      role: "user",
      content: question,
      sources: [],
      response_metadata: {},
      created_at: new Date().toISOString(),
    },
    {
      id: assistant_message_id,
      conversation_id,
      role: "assistant",
      content: answer,
      sources,
      response_metadata: metadata,
      created_at: new Date().toISOString(),
    },
  ];
}

export default function ChatInterface() {
  const [conversations, setConversations] =
    useState<Conversation[]>([]);

  const [activeId, setActiveId] =
    useState<number | null>(null);

  const [messages, setMessages] =
    useState<ChatMessageType[]>([]);

  const [documents, setDocuments] =
    useState<ManagedDocument[]>([]);

  const [selectedDocument, setSelectedDocument] =
    useState("");

  const [question, setQuestion] = useState("");

  const [initialLoading, setInitialLoading] =
    useState(true);

  const [messagesLoading, setMessagesLoading] =
    useState(false);

  const [busy, setBusy] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const [streamText, setStreamText] = useState("");
  const [streamStatus, setStreamStatus] = useState("");
  const [error, setError] = useState("");

  const [historyOpen, setHistoryOpen] = useState(true);
  const [mobileHistoryOpen, setMobileHistoryOpen] = useState(false);

  function toggleHistory() {
    if (window.matchMedia("(min-width: 1024px)").matches) {
      setHistoryOpen((previous) => !previous);
    } else {
      setMobileHistoryOpen((previous) => !previous);
    }
  }

  useEffect(() => {
    const media = window.matchMedia("(min-width: 1024px)");
    const close = () => setMobileHistoryOpen(false);
    const escape = (event: KeyboardEvent) => {
      if (event.key === "Escape") close();
    };
    media.addEventListener("change", close);
    window.addEventListener("keydown", escape);
    return () => {
      media.removeEventListener("change", close);
      window.removeEventListener("keydown", escape);
    };
  }, []);

  const operationLock = useRef(false);

  const controllerRef =
    useRef<AbortController | null>(null);

  const messagesEndRef =
    useRef<HTMLDivElement>(null);

  const mountedRef = useRef(true);

  useEffect(() => {
    let active = true;

    mountedRef.current = true;

    Promise.all([
      listConversations(),
      loadManagedDocuments(),
    ])
      .then(([conversationData, documentData]) => {
        if (!active) {
          return;
        }

        setConversations(conversationData);

        setDocuments(
          documentData.filter(
            (document) =>
              document.status === "completed" &&
              document.embedding?.is_ready &&
              document.embedding.total_chunks > 0
          )
        );
      })
      .catch((error: unknown) => {
        if (active) {
          setError(getErrorMessage(error));
        }
      })
      .finally(() => {
        if (active) {
          setInitialLoading(false);
        }
      });

    return () => {
      active = false;
      mountedRef.current = false;
      controllerRef.current?.abort();
    };
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: streaming ? "instant" : "smooth",
      block: "end",
    });
  }, [messages, streamText, streaming]);

  async function refreshConversations() {
    const result = await listConversations();

    if (mountedRef.current) {
      setConversations(result);
    }
  }

  function handleNewConversation() {
    if (operationLock.current) {
      return;
    }

    setMobileHistoryOpen(false);
    setActiveId(null);
    setMessages([]);
    setQuestion("");
    setStreamText("");
    setStreamStatus("");
    setError("");
    setSelectedDocument("");
  }

  async function handleSelectConversation(id: number) {
    if (operationLock.current) {
      return;
    }

    operationLock.current = true;

    setBusy(true);
    setMessagesLoading(true);
    setError("");
    setStreamText("");
    setStreamStatus("");

    try {
      const result = await listMessages(id);

      if (!mountedRef.current) {
        return;
      }

      setMobileHistoryOpen(false);
      setActiveId(id);
      setMessages(result);
      setQuestion("");
      setSelectedDocument("");
    } catch (error) {
      if (mountedRef.current) {
        setError(getErrorMessage(error));
      }
    } finally {
      operationLock.current = false;

      if (mountedRef.current) {
        setBusy(false);
        setMessagesLoading(false);
      }
    }
  }

  async function handleRename(
    id: number,
    title: string
  ) {
    if (operationLock.current) {
      return;
    }

    operationLock.current = true;
    setBusy(true);
    setError("");

    try {
      const updated =
        await renameConversation(id, title);

      if (mountedRef.current) {
        setConversations((previous) =>
          previous.map((conversation) =>
            conversation.id === id
              ? updated
              : conversation
          )
        );
      }
    } catch (error) {
      if (mountedRef.current) {
        setError(getErrorMessage(error));
      }
    } finally {
      operationLock.current = false;

      if (mountedRef.current) {
        setBusy(false);
      }
    }
  }

  async function handleDelete(id: number) {
    if (operationLock.current) {
      return;
    }

    operationLock.current = true;
    setBusy(true);
    setError("");

    try {
      await deleteConversation(id);

      if (!mountedRef.current) {
        return;
      }

      setConversations((previous) =>
        previous.filter(
          (conversation) => conversation.id !== id
        )
      );

      if (activeId === id) {
        setActiveId(null);
        setMessages([]);
        setQuestion("");
        setSelectedDocument("");
      }
    } catch (error) {
      if (mountedRef.current) {
        setError(getErrorMessage(error));
      }
    } finally {
      operationLock.current = false;

      if (mountedRef.current) {
        setBusy(false);
      }
    }
  }

  async function handleSend(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    const text = question.trim();

    if (
      text.length < 2 ||
      text.length > 1000 ||
      operationLock.current
    ) {
      return;
    }

    operationLock.current = true;

    const controller = new AbortController();
    controllerRef.current = controller;

    setBusy(true);
    setStreaming(true);
    setStreamText("");
    setStreamStatus("Preparing your question...");
    setError("");
    setQuestion("");

    let conversationId = activeId;
    let finalReceived = false;

    const previousMessages = messages;

    try {
      if (conversationId === null) {
        const conversation =
          await createConversation();

        if (
          !mountedRef.current ||
          controller.signal.aborted
        ) {
          throw new DOMException(
            "Request aborted",
            "AbortError"
          );
        }

        conversationId = conversation.id;

        setActiveId(conversation.id);

        setConversations((previous) => [
          conversation,
          ...previous,
        ]);
      }

      const currentConversationId = conversationId;

      const temporaryMessage =
        createTemporaryMessage(
          -1,
          currentConversationId,
          "user",
          text
        );

      setMessages([
        ...previousMessages,
        temporaryMessage,
      ]);

      await streamConversation(
        currentConversationId,
        {
          question: text,
          top_k: 5,
          min_similarity: 0.25,
          document_id: selectedDocument
            ? Number(selectedDocument)
            : null,
        },
        {
          onStatus: (data) => {
            if (!mountedRef.current) {
              return;
            }

            setStreamStatus(
              data.message ||
              data.stage ||
              data.status ||
              "Processing your question..."
            );
          },

          onToken: (data) => {
            if (!mountedRef.current) {
              return;
            }

            setStreamText((previous) =>
              previous + data.content
            );
          },

          onDone: (data) => {
            finalReceived = true;

            if (!mountedRef.current) {
              return;
            }

            // Replace provisional content with
            // the validated, persisted backend answer.
            setMessages([
              ...previousMessages,
              ...createFinalMessages(data),
            ]);

            setStreamText("");
            setStreamStatus("");
            setStreaming(false);
          },
        },
        controller.signal
      );

      try {
        await refreshConversations();
      } catch {
        if (mountedRef.current) {
          setError(
            "Answer saved, but conversation history could not refresh."
          );
        }
      }
    } catch (error) {
      if (!mountedRef.current) {
        return;
      }

      if (!finalReceived) {
        setMessages(previousMessages);
        setQuestion(text);
        setStreamText("");

        if (controller.signal.aborted) {
          setError(
            "Stopped receiving the response. Reload the conversation to check whether the server saved an answer."
          );
        } else {
          setError(getErrorMessage(error));
        }
      }

      if (conversationId !== null) {
        try {
          const savedMessages =
            await listMessages(conversationId);

          if (mountedRef.current) {
            setMessages(savedMessages);
          }
        } catch {
          // Keep the last known message history.
        }
      }
    } finally {
      controllerRef.current = null;
      operationLock.current = false;

      if (mountedRef.current) {
        setBusy(false);
        setStreaming(false);
        setStreamStatus("");
        setStreamText("");
      }
    }
  }

  function stopStreaming() {
    controllerRef.current?.abort();
  }

  const provisionalMessage =
    createTemporaryMessage(
      -2,
      activeId ?? 0,
      "assistant",
      streamText
    );

  return (
    <div className="relative flex h-full min-h-0
    w-full overflow-hidden">

      {/* Conversation history */}

      {mobileHistoryOpen && (
        <button
          type="button"
          aria-label="Close conversation history overlay"
          onClick={() => setMobileHistoryOpen(false)}
          className="absolute inset-0 z-10 bg-black/60 lg:hidden"
        />
      )}

      <div id="conversation-history" className={`absolute inset-y-0 left-0 z-20
        w-64 max-w-[85%] flex-col overflow-hidden bg-[#101725] shadow-xl
        lg:relative lg:w-60 lg:shrink-0 lg:shadow-none
        ${mobileHistoryOpen ? "flex" : "hidden"}
        ${historyOpen ? "lg:flex" : "lg:hidden"}`}>
          <div className="flex shrink-0 items-center justify-between border-b border-slate-800 p-3 lg:hidden">
            <span className="text-sm font-medium text-white">Conversations</span>
            <button type="button" aria-label="Close conversation history"
              onClick={() => setMobileHistoryOpen(false)}
              className="rounded-lg p-2 hover:bg-slate-800">
              <X size={20} />
            </button>
          </div>
          <div className="min-h-0 flex-1 overflow-hidden">

          <ConversationList
            conversations={conversations}
            activeId={activeId}
            loading={initialLoading}
            disabled={busy || initialLoading}
            onNew={handleNewConversation}
            onSelect={(id) =>
              void handleSelectConversation(id)
            }
            onRename={(id, title) =>
              void handleRename(id, title)
            }
            onDelete={(id) =>
              void handleDelete(id)
            }
          />

          </div>
        </div>

      {/* Main chat panel */}

      <section className="flex min-h-0 min-w-0
      flex-1 flex-col">

        <div className="flex shrink-0 items-center
        gap-3 border-b border-slate-800
        px-4 py-3">

          <button
            type="button"
            onClick={toggleHistory}
            aria-controls="conversation-history"
            aria-label="Toggle conversation history"
            className="rounded-lg p-2 text-slate-400
            hover:bg-slate-800 hover:text-white"
          >
            <PanelLeft size={20} />
          </button>

          <div className="min-w-0 flex-1">

            <p className="truncate text-sm
            font-semibold text-white">

              {conversations.find(
                (conversation) =>
                  conversation.id === activeId
              )?.title || "New conversation"}

            </p>

            <p className="mt-1 text-xs text-slate-500">
              Document-grounded AI assistant
            </p>

          </div>

          <div className="hidden items-center gap-2
          rounded-full border border-slate-800
          px-3 py-1.5 text-xs text-slate-400 sm:flex">

            <Cpu
              size={14}
              className="text-emerald-400"
            />

            AI assistant

          </div>

        </div>

        {/* Error notification */}

        {error && (
          <div role="alert" className="mx-4 mt-4
          flex shrink-0 items-start gap-3
          rounded-xl border border-red-500/30
          bg-red-500/10 p-3 text-sm text-red-300">

            <AlertCircle
              size={18}
              className="shrink-0"
            />

            <span className="flex-1">{error}</span>

            <button
              aria-label="Dismiss error"
              onClick={() => setError("")}
            >
              <X size={17} />
            </button>

          </div>
        )}

        {/* Messages */}

        <div className="min-h-0 flex-1
        overflow-y-auto overflow-x-hidden">

          <div className="mx-auto flex min-h-full
          w-full min-w-0 max-w-4xl flex-col px-3
          py-4 sm:px-4 sm:py-8 md:px-8">

            {initialLoading || messagesLoading ? (
              <div className="flex flex-1
              items-center justify-center gap-3
              text-sm text-slate-400">

                <LoaderCircle
                  size={24}
                  className="animate-spin
                  text-indigo-400"
                />

                Loading your workspace...

              </div>
            ) : messages.length === 0 &&
              !streaming ? (
              <div className="my-auto py-8">

                <div className="mx-auto mb-6 flex
                h-16 w-16 items-center
                justify-center rounded-2xl
                bg-indigo-600">

                  <BrainCircuit size={34} />

                </div>

                <h1 className="text-center text-2xl sm:text-3xl
                font-bold tracking-tight text-white
                md:text-4xl">

                  Your knowledge. Simplified.

                </h1>

                <p className="mx-auto mt-4 max-w-lg
                text-center text-sm leading-6
                text-slate-400">

                  Ask questions about your organization&apos;s
                  documents and receive answers with
                  source references.

                </p>

                <div className="mx-auto mt-8 grid
                max-w-2xl gap-3 sm:grid-cols-2">

                  {suggestions.map((suggestion) => (
                    <button
                      key={suggestion.title}
                      disabled={busy}
                      onClick={() =>
                        setQuestion(suggestion.question)
                      }
                      className="rounded-xl border
                      border-slate-800 bg-[#111827]
                      p-4 text-left
                      hover:border-indigo-500/50
                      hover:bg-slate-800"
                    >

                      <suggestion.icon
                        size={21}
                        className="mb-3 text-indigo-400"
                      />

                      <p className="text-sm
                      font-medium text-white">
                        {suggestion.title}
                      </p>

                      <p className="mt-2 line-clamp-2
                      text-xs leading-5 text-slate-500">
                        {suggestion.question}
                      </p>

                    </button>
                  ))}

                </div>

              </div>
            ) : (
              <div className="space-y-8">

                {messages.map((message) => (
                  <ChatMessage
                    key={message.id}
                    message={message}
                  />
                ))}

                {streaming && (
                  <>

                    <ChatMessage
                      message={provisionalMessage}
                      streaming
                    />

                    {streamStatus && (
                      <div role="status"
                        className="ml-12 flex
                        items-center gap-2 text-xs
                        text-indigo-300">

                        <LoaderCircle
                          size={14}
                          className="animate-spin"
                        />

                        {streamStatus}

                      </div>
                    )}

                  </>
                )}

              </div>
            )}

            <div ref={messagesEndRef} />

          </div>

        </div>

        {/* Question input */}

        <div className="shrink-0 px-2 pb-2 sm:px-4 sm:pb-4 md:px-8">

          <div className="mx-auto max-w-4xl">

            <form
              onSubmit={handleSend}
              className="rounded-2xl border
              border-slate-700 bg-[#111827]
              p-3 focus-within:border-indigo-500/60"
            >

              <textarea
                value={question}
                disabled={busy || initialLoading}
                maxLength={1000}
                rows={3}
                aria-label="Ask a question"
                placeholder="Ask anything about your documents..."
                onChange={(event) =>
                  setQuestion(event.target.value)
                }
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault();

                    event.currentTarget.form
                      ?.requestSubmit();
                  }
                }}
                className="w-full resize-none
                bg-transparent px-2 py-2
                text-sm leading-6 text-white
                outline-none placeholder:text-slate-500"
              />

              <div className="flex flex-wrap
              items-center justify-between gap-2">

                <div className="flex min-w-0 flex-1
                items-center gap-2">

                  <Files
                    size={17}
                    className="shrink-0 text-slate-500"
                  />

                  <select
                    aria-label="Select document"
                    value={selectedDocument}
                    disabled={busy || initialLoading}
                    onChange={(event) =>
                      setSelectedDocument(
                        event.target.value
                      )
                    }
                    className="min-w-0 w-full max-w-48 truncate
                    rounded-lg bg-slate-800
                    px-2 py-2 text-xs text-slate-300
                    outline-none"
                  >

                    <option value="">
                      All documents
                    </option>

                    {documents.map((document) => (
                      <option
                        key={document.id}
                        value={document.id}
                      >
                        {document.filename}
                      </option>
                    ))}

                  </select>

                </div>

                <div className="flex shrink-0
                items-center gap-2 sm:gap-3">

                  <span className="text-xs
                  text-slate-600">
                    {question.length}/1000
                  </span>

                  {streaming ? (
                    <button
                      type="button"
                      onClick={stopStreaming}
                      title="Stop receiving response"
                      aria-label="Stop receiving response"
                      className="flex h-10 w-10
                      items-center justify-center
                      rounded-xl bg-slate-700
                      hover:bg-slate-600"
                    >

                      <Square
                        size={17}
                        fill="currentColor"
                      />

                    </button>
                  ) : (
                    <button
                      type="submit"
                      disabled={
                        busy ||
                        initialLoading ||
                        question.trim().length < 2
                      }
                      aria-label="Send question"
                      className="flex h-10 w-10
                      items-center justify-center
                      rounded-xl bg-indigo-600
                      hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed"
                    >

                      <ArrowUp size={22} />

                    </button>
                  )}

                </div>

              </div>

            </form>

            <div className="mt-3 flex flex-wrap
            items-center justify-center gap-3
            text-[11px] text-slate-500">

              <span className="flex
              items-center gap-1">

                <ShieldCheck size={13} />

                Private workspace

              </span>

              <span>·</span>

              <span>AI assistant</span>

              <span>·</span>

              <span>Document sources</span>

            </div>

          </div>

        </div>

      </section>

    </div>
  );
}
