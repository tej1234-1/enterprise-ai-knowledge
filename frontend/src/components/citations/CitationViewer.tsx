
"use client";

import { useEffect, useState } from "react";

import {
  FileText,
  Download,
  X,
  LoaderCircle,
  AlertCircle,
  ExternalLink,
} from "lucide-react";

import { getDocumentFile } from "@/lib/documents";
import type { CitationSource } from "@/types/chat";

interface CitationViewerProps {
  source: CitationSource;
  onClose: () => void;
}

export default function CitationViewer({
  source,
  onClose,
}: CitationViewerProps) {
  const [url, setUrl] = useState("");
  const [error, setError] = useState("");

  const isPDF = source.filename
    .trim()
    .toLowerCase()
    .endsWith(".pdf");

  const page = Math.max(
    1,
    source.page_number ?? 1
  );

  useEffect(() => {
    let active = true;
    let objectUrl = "";

    getDocumentFile(source.document_id)
      .then((blob) => {
        if (!active) {
          return;
        }

        const fileBlob = isPDF
          ? new Blob([blob], {
              type: "application/pdf",
            })
          : blob;

        objectUrl =
          URL.createObjectURL(fileBlob);

        setUrl(objectUrl);
      })
      .catch((error: unknown) => {
        if (active) {
          setError(
            error instanceof Error
              ? error.message
              : "Unable to retrieve the source document."
          );
        }
      });

    return () => {
      active = false;

      if (objectUrl) {
        URL.revokeObjectURL(objectUrl);
      }
    };
  }, [source.document_id, isPDF]);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        onClose();
      }
    }

    window.addEventListener(
      "keydown",
      handleKeyDown
    );

    return () => {
      window.removeEventListener(
        "keydown",
        handleKeyDown
      );
    };
  }, [onClose]);

  function downloadFile() {
    if (!url) {
      return;
    }

    const link =
      document.createElement("a");

    link.href = url;
    link.download = source.filename;

    document.body.appendChild(link);
    link.click();
    link.remove();
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Citation source viewer"
      className="fixed inset-0 z-[100] flex
      items-center justify-center
      bg-black/80 p-3 md:p-6"
    >

      <div className="flex h-[92dvh] w-full
      max-w-[1500px] flex-col overflow-hidden
      rounded-2xl border border-slate-700
      bg-[#111827]">

        <header className="flex shrink-0
        items-center gap-3 border-b
        border-slate-800 p-4">

          <FileText
            size={25}
            className="shrink-0 text-indigo-400"
          />

          <div className="min-w-0 flex-1">

            <h2 className="truncate text-sm
            font-semibold text-white">
              {source.filename}
            </h2>

            <p className="mt-1 text-xs
            text-slate-400">

              Source {source.source_id}

              {source.page_number !== null
                ? ` · Page ${source.page_number}`
                : " · Document excerpt"}

            </p>

          </div>

          {url && isPDF && (
            <a
              href={`${url}#page=${page}`}
              target="_blank"
              rel="noopener noreferrer"
              title="Open PDF in new tab"
              aria-label="Open PDF in new tab"
              className="rounded-lg p-2
              text-slate-400 hover:bg-slate-700
              hover:text-white"
            >
              <ExternalLink size={19} />
            </a>
          )}

          <button
            disabled={!url}
            onClick={downloadFile}
            title="Download source document"
            aria-label="Download source document"
            className="rounded-lg p-2
            text-slate-400 hover:bg-slate-700
            hover:text-white"
          >
            <Download size={20} />
          </button>

          <button
            onClick={onClose}
            aria-label="Close citation viewer"
            className="rounded-lg p-2
            text-slate-400 hover:bg-slate-700
            hover:text-white"
          >
            <X size={23} />
          </button>

        </header>

        <div className="flex min-h-0 flex-1
        flex-col lg:flex-row">

          {/* Original document */}

          <section className="flex min-h-0
          min-w-0 flex-1 flex-col bg-slate-900">

            {error ? (
              <div className="flex flex-1
              flex-col items-center
              justify-center gap-4 p-8
              text-center">

                <AlertCircle
                  size={38}
                  className="text-red-400"
                />

                <h3 className="font-semibold">
                  Source unavailable
                </h3>

                <p className="max-w-md text-sm
                text-slate-400">
                  {error}
                </p>

                <p className="text-xs
                text-slate-500">
                  The original document may
                  have been deleted or access
                  may no longer be available.
                </p>

              </div>
            ) : !url ? (
              <div className="flex flex-1
              items-center justify-center
              gap-3 text-sm text-slate-400">

                <LoaderCircle
                  size={24}
                  className="animate-spin
                  text-indigo-400"
                />

                Loading original document...

              </div>
            ) : isPDF ? (
              <iframe
                src={`${url}#page=${page}`}
                title={`Source PDF page ${page}`}
                className="h-full min-h-0
                w-full flex-1 bg-white"
              />
            ) : (
              <div className="flex flex-1
              flex-col items-center
              justify-center gap-4 p-8
              text-center">

                <FileText
                  size={55}
                  className="text-indigo-400"
                />

                <h3 className="font-semibold">
                  Word document
                </h3>

                <p className="max-w-md text-sm
                text-slate-400">
                  Download the original DOCX
                  file or read the retrieved
                  source excerpt.
                </p>

                <button
                  onClick={downloadFile}
                  className="flex items-center
                  gap-2 rounded-xl
                  bg-indigo-600 px-5 py-3
                  text-sm font-semibold
                  hover:bg-indigo-500"
                >
                  <Download size={18} />
                  Download document
                </button>

              </div>
            )}

          </section>

          {/* Citation details */}

          <aside className="max-h-[35vh]
          shrink-0 overflow-y-auto
          border-t border-slate-800
          p-5 lg:max-h-none lg:w-80
          lg:border-l lg:border-t-0">

            <p className="text-[11px]
            font-semibold uppercase
            tracking-wider text-slate-500">
              Retrieved source
            </p>

            <h3 className="mt-3 text-lg
            font-semibold text-white">
              {source.source_id}
            </h3>

            <div className="mt-5 rounded-xl
            border border-slate-800
            bg-slate-900/50 p-4">

              <p className="text-xs
              text-slate-400">
                Retrieval similarity
              </p>

              <p className="mt-2 text-2xl
              font-bold text-indigo-400">

                {(source.similarity_score * 100)
                  .toFixed(1)}%

              </p>

              <div className="mt-3 h-2
              overflow-hidden rounded-full
              bg-slate-800">

                <div
                  className="h-full rounded-full
                  bg-indigo-500"
                  style={{
                    width: `${Math.max(
                      0,
                      Math.min(
                        100,
                        source.similarity_score * 100
                      )
                    )}%`,
                  }}
                />

              </div>

              <p className="mt-3 text-[11px]
              leading-5 text-slate-500">
                Semantic similarity measures
                retrieval relevance, not
                answer accuracy.
              </p>

            </div>

            <div className="mt-6 space-y-3
            text-xs text-slate-400">

              <div className="flex
              justify-between gap-3">
                <span>Document ID</span>
                <span>{source.document_id}</span>
              </div>

              <div className="flex
              justify-between gap-3">
                <span>Chunk ID</span>
                <span>{source.chunk_id}</span>
              </div>

              <div className="flex
              justify-between gap-3">
                <span>Page</span>
                <span>
                  {source.page_number ?? "N/A"}
                </span>
              </div>

            </div>

            <div className="mt-6 border-t
            border-slate-800 pt-5">

              <h4 className="text-sm
              font-semibold text-white">
                Source excerpt
              </h4>

              <p className="mt-3
              whitespace-pre-wrap break-words
              text-sm leading-6 text-slate-400">
                {source.excerpt || source.content}
              </p>

            </div>

            <details className="mt-5 rounded-xl
            border border-slate-800 p-3">

              <summary className="cursor-pointer
              text-xs font-medium text-indigo-300">
                View full retrieved chunk
              </summary>

              <p className="mt-3
              whitespace-pre-wrap break-words
              text-xs leading-6 text-slate-400">
                {source.content}
              </p>

            </details>

          </aside>

        </div>

      </div>

    </div>
  );
}
