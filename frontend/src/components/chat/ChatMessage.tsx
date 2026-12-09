
"use client";

import { useState } from "react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  BrainCircuit,
  UserRound,
  Copy,
  Check,
  LoaderCircle,
  ShieldCheck,
} from "lucide-react";

import CitationCard from "@/components/citations/CitationCard";
import CitationViewer from "@/components/citations/CitationViewer";

import type {
  ChatMessage as ChatMessageType,
  CitationSource,
} from "@/types/chat";

interface ChatMessageProps {
  message: ChatMessageType;
  streaming?: boolean;
}

export default function ChatMessage({
  message,
  streaming = false,
}: ChatMessageProps) {
  const [copied, setCopied] = useState(false);

  const [activeSource, setActiveSource] =
    useState<CitationSource | null>(null);

  const isUser = message.role === "user";

  async function copyMessage() {
    try {
      await navigator.clipboard.writeText(
        message.content
      );

      setCopied(true);

      window.setTimeout(() => {
        setCopied(false);
      }, 2000);
    } catch {
      setCopied(false);
    }
  }

  if (isUser) {
    return (
      <div className="flex justify-end gap-3">
        <div className="max-w-[85%] whitespace-pre-wrap
          break-words rounded-2xl rounded-tr-sm
          bg-[#263149] px-5 py-4 text-sm leading-7
          text-slate-100">

          {message.content}

        </div>

        <div className="flex h-9 w-9 shrink-0
          items-center justify-center rounded-xl
          bg-slate-800">

          <UserRound size={19} />

        </div>
      </div>
    );
  }

  return (
    <div className="flex items-start gap-3">

      {/* Assistant avatar */}

      <div className="flex h-9 w-9 shrink-0
        items-center justify-center rounded-xl
        bg-indigo-600">

        <BrainCircuit size={20} />

      </div>

      <div className="min-w-0 flex-1">

        {/* Assistant name */}

        <div className="mb-3 flex items-center gap-2">

          <span className="text-sm font-semibold text-white">
            Knowledge AI
          </span>

          {streaming && (
            <LoaderCircle
              size={14}
              className="animate-spin text-indigo-400"
            />
          )}

        </div>

        {/* AI answer */}

        {message.content ? (
          <div className="space-y-3 break-words
            text-sm leading-7 text-slate-200
            [&_p]:mb-3
            [&_h1]:mb-3 [&_h1]:text-xl [&_h1]:font-bold
            [&_h2]:mb-3 [&_h2]:text-lg [&_h2]:font-bold
            [&_h3]:mb-2 [&_h3]:font-semibold
            [&_ul]:list-disc [&_ul]:pl-6
            [&_ol]:list-decimal [&_ol]:pl-6
            [&_li]:mb-1
            [&_strong]:text-white
            [&_blockquote]:border-l-2
            [&_blockquote]:border-indigo-500
            [&_blockquote]:pl-4
            [&_pre]:overflow-x-auto
            [&_pre]:rounded-xl
            [&_pre]:bg-slate-950
            [&_pre]:p-4
            [&_code]:rounded
            [&_code]:bg-slate-900
            [&_code]:px-1
            [&_table]:block
            [&_table]:overflow-x-auto
            [&_th]:border
            [&_th]:border-slate-700
            [&_th]:p-2
            [&_td]:border
            [&_td]:border-slate-700
            [&_td]:p-2">

            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              skipHtml
              components={{
                img: () => null,

                a: ({ children }) => (
                  <span className="text-indigo-300">
                    {children}
                  </span>
                ),

                p: ({ children }) => {
                  const items = Array.isArray(children)
                    ? children
                    : [children];

                  return (
                    <p>
                      {items.map((child, index) => {
                        if (
                          typeof child !== "string" ||
                          streaming
                        ) {
                          return (
                            <span key={index}>
                              {child}
                            </span>
                          );
                        }

                        return (
                          <span key={index}>
                            {child
                              .split(/(\[S\d+\])/g)
                              .map((part, partIndex) => {
                                const match = part.match(
                                  /^\[(S\d+)\]$/
                                );

                                const source = match
                                  ? message.sources.find(
                                      (item) =>
                                        item.source_id ===
                                        match[1]
                                    )
                                  : undefined;

                                return source ? (
                                  <button
                                    key={partIndex}
                                    type="button"
                                    onClick={() =>
                                      setActiveSource(source)
                                    }
                                    title={`Open ${source.filename}`}
                                    className="mx-0.5
                                      inline-flex rounded-md
                                      bg-indigo-500/15
                                      px-1.5 py-0.5 text-xs
                                      font-semibold
                                      text-indigo-300
                                      hover:bg-indigo-500/30"
                                  >
                                    {part}
                                  </button>
                                ) : (
                                  <span key={partIndex}>
                                    {part}
                                  </span>
                                );
                              })}
                          </span>
                        );
                      })}
                    </p>
                  );
                },
              }}
            >
              {message.content}
            </ReactMarkdown>

            {streaming && (
              <span className="inline-block h-4 w-2
                animate-pulse bg-indigo-400" />
            )}

          </div>
        ) : (
          <div className="flex items-center gap-2
            text-sm text-slate-500">

            <LoaderCircle
              size={16}
              className="animate-spin"
            />

            Preparing your answer...

          </div>
        )}

        {/* Document citation cards */}

        {!streaming && message.sources.length > 0 && (
          <div className="mt-5">

            <div className="mb-3 flex items-center gap-2
              text-xs font-medium text-slate-400">

              <ShieldCheck
                size={15}
                className="text-indigo-400"
              />

              Document sources

            </div>

            <div className="grid gap-2 sm:grid-cols-2">

              {message.sources.map((source) => (
                <CitationCard
                  key={source.source_id}
                  source={source}
                />
              ))}

            </div>

          </div>
        )}

        {/* Answer actions and metadata */}

        {!streaming && (
          <div className="mt-4 flex flex-wrap
            items-center gap-4">

            <button
              type="button"
              onClick={() => void copyMessage()}
              aria-label="Copy answer"
              title="Copy answer"
              className="flex items-center gap-1.5
                rounded-lg p-1.5 text-xs text-slate-500
                hover:bg-slate-800 hover:text-white"
            >

              {copied ? (
                <Check size={15} />
              ) : (
                <Copy size={15} />
              )}

              {copied ? "Copied" : "Copy"}

            </button>

            {typeof message.response_metadata
              .total_time_ms === "number" && (
              <span className="text-xs text-slate-500">
                {(
                  message.response_metadata.total_time_ms /
                  1000
                ).toFixed(1)}s
              </span>
            )}

            {typeof message.response_metadata
              .model === "string" && (
              <span className="text-xs text-slate-500">
                {message.response_metadata.model}
              </span>
            )}

          </div>
        )}

      </div>

      {/* Inline citation PDF viewer */}

      {activeSource && (
        <CitationViewer
          source={activeSource}
          onClose={() => setActiveSource(null)}
        />
      )}

    </div>
  );
}
