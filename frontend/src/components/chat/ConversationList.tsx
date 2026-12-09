
"use client";

import {
  Plus,
  MessageSquare,
  Pencil,
  Trash2,
  LoaderCircle,
} from "lucide-react";

import type { Conversation } from "@/types/chat";

interface ConversationListProps {
  conversations: Conversation[];
  activeId: number | null;
  loading: boolean;
  disabled: boolean;
  onNew: () => void;
  onSelect: (id: number) => void;
  onRename: (id: number, title: string) => void;
  onDelete: (id: number) => void;
}

export default function ConversationList({
  conversations,
  activeId,
  loading,
  disabled,
  onNew,
  onSelect,
  onRename,
  onDelete,
}: ConversationListProps) {
  function handleRename(conversation: Conversation) {
    const title = window.prompt(
      "Enter a new conversation title:",
      conversation.title
    );

    if (title?.trim()) {
      onRename(
        conversation.id,
        title.trim().slice(0, 150)
      );
    }
  }

  function handleDelete(conversation: Conversation) {
    if (
      window.confirm(
        `Delete "${conversation.title}" and all its messages?`
      )
    ) {
      onDelete(conversation.id);
    }
  }

  return (
    <aside className="flex h-full w-full flex-col
    border-r border-slate-800 bg-[#111827] p-3">

      <button
        disabled={disabled}
        onClick={onNew}
        className="flex w-full items-center justify-center
        gap-2 rounded-xl bg-indigo-600 px-3 py-3
        text-sm font-semibold hover:bg-indigo-500"
      >

        <Plus size={18} />

        New conversation

      </button>

      <p className="mb-3 mt-7 px-2 text-[11px]
      font-semibold uppercase tracking-wider
      text-slate-500">

        Conversation history

      </p>

      <div className="min-h-0 flex-1 space-y-1
      overflow-y-auto">

        {loading ? (
          <div className="flex justify-center p-5">
            <LoaderCircle
              size={20}
              className="animate-spin text-indigo-400"
            />
          </div>
        ) : conversations.length === 0 ? (
          <p className="px-2 py-4 text-xs
          leading-5 text-slate-500">
            Your conversations will appear here.
          </p>
        ) : (
          conversations.map((conversation) => (
            <div
              key={conversation.id}
              className={`group flex items-center
              gap-1 rounded-lg
              ${
                activeId === conversation.id
                  ? "bg-indigo-500/15 text-indigo-300"
                  : "text-slate-400 hover:bg-slate-800"
              }`}
            >

              <button
                disabled={disabled}
                onClick={() =>
                  onSelect(conversation.id)
                }
                className="flex min-w-0 flex-1
                items-center gap-2 px-2 py-3
                text-left text-xs"
              >

                <MessageSquare
                  size={15}
                  className="shrink-0"
                />

                <span
                  title={conversation.title}
                  className="truncate"
                >
                  {conversation.title}
                </span>

              </button>

              <button
                disabled={disabled}
                title="Rename conversation"
                aria-label="Rename conversation"
                onClick={() =>
                  handleRename(conversation)
                }
                className="rounded p-1.5
                hover:bg-slate-700"
              >
                <Pencil size={13} />
              </button>

              <button
                disabled={disabled}
                title="Delete conversation"
                aria-label="Delete conversation"
                onClick={() =>
                  handleDelete(conversation)
                }
                className="mr-1 rounded p-1.5
                hover:bg-red-500/10 hover:text-red-400"
              >
                <Trash2 size={13} />
              </button>

            </div>
          ))
        )}

      </div>

      <div className="mt-3 border-t
      border-slate-800 pt-3">

        <p className="text-center text-xs text-slate-500">
          Private conversation history
        </p>

      </div>

    </aside>
  );
}
