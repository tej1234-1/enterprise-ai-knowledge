
"use client";

import { useState } from "react";

import {
  FileText,
  ExternalLink,
} from "lucide-react";

import CitationViewer from
  "@/components/citations/CitationViewer";

import type { CitationSource } from "@/types/chat";

export default function CitationCard({
  source,
}: {
  source: CitationSource;
}) {
  const [open, setOpen] = useState(false);

  return (
    <>

      <button
        type="button"
        onClick={() => setOpen(true)}
        className="w-full rounded-xl border
        border-slate-800 bg-[#111827]
        p-4 text-left transition-colors
        hover:border-indigo-500/50
        hover:bg-slate-800/50"
      >

        <div className="flex items-start gap-3">

          <div className="rounded-lg
          bg-indigo-500/10 p-2">

            <FileText
              size={19}
              className="text-indigo-400"
            />

          </div>

          <div className="min-w-0 flex-1">

            <p
              title={source.filename}
              className="truncate text-xs
              font-semibold text-slate-200"
            >
              {source.filename}
            </p>

            <p className="mt-1 text-[11px]
            text-slate-500">

              {source.source_id}

              {source.page_number !== null
                ? ` · Page ${source.page_number}`
                : " · Document excerpt"}

            </p>

          </div>

          <ExternalLink
            size={15}
            className="shrink-0 text-indigo-400"
          />

        </div>

        <p className="mt-3 line-clamp-3
        text-xs leading-5 text-slate-400">
          {source.excerpt || source.content}
        </p>

        <div className="mt-3 flex
        items-center justify-between gap-2">

          <span className="text-[10px]
          text-slate-500">
            Retrieval similarity
          </span>

          <span className="text-xs
          font-medium text-indigo-300">

            {(source.similarity_score * 100)
              .toFixed(1)}%

          </span>

        </div>

      </button>

      {open && (
        <CitationViewer
          source={source}
          onClose={() => setOpen(false)}
        />
      )}

    </>
  );
}
