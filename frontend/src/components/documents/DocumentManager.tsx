
"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type DragEvent,
} from "react";

import {
  UploadCloud,
  FileText,
  Files,
  CheckCircle2,
  Clock3,
  Search,
  RefreshCw,
  Trash2,
  Eye,
  Download,
  BrainCircuit,
  LoaderCircle,
  AlertCircle,
  X,
  HardDrive,
  ShieldCheck,
} from "lucide-react";

import { useAuth } from "@/context/AuthContext";

import {
  loadManagedDocuments,
  uploadDocument,
  prepareDocumentForAI,
  deleteDocument,
  getDocumentFile,
} from "@/lib/documents";

import type {
  ManagedDocument,
  PipelineStage,
} from "@/types/documents";

import {
  IS_CLOUD,
  MAX_FILE_SIZE,
  MAX_FILE_SIZE_MB,
} from "@/lib/config";

const pipelineLabels: Record<PipelineStage, string> = {
  idle: "",
  uploading: "Uploading document...",
  extracting: "Extracting document text...",
  chunking: "Generating document chunks...",
  embedding: "Generating AI embeddings...",
  completed: "Document is ready for AI queries.",
  failed: "Document preparation failed.",
};

const pipelineProgress: Record<PipelineStage, number> = {
  idle: 0,
  uploading: 15,
  extracting: 35,
  chunking: 60,
  embedding: 85,
  completed: 100,
  failed: 0,
};

function formatFileSize(bytes: number) {
  if (bytes < 1024) {
    return `${bytes} B`;
  }

  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

function isAIReady(document: ManagedDocument) {
  return (
    document.status === "completed" &&
    document.embedding?.is_ready === true &&
    document.embedding.total_chunks > 0
  );
}

function getStatus(document: ManagedDocument) {
  if (isAIReady(document)) {
    return {
      label: "AI ready",
      className: "bg-emerald-500/10 text-emerald-400",
    };
  }

  if (document.status === "failed") {
    return {
      label: "Failed",
      className: "bg-red-500/10 text-red-400",
    };
  }

  if (document.status === "processing") {
    return {
      label: "Processing",
      className: "bg-blue-500/10 text-blue-400",
    };
  }

  if (document.status === "completed") {
    return {
      label: document.embedding
        ? "Needs indexing"
        : "Status unavailable",
      className: "bg-amber-500/10 text-amber-400",
    };
  }

  return {
    label: "Pending",
    className: "bg-slate-700 text-slate-300",
  };
}

export default function DocumentManager() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";

  const [documents, setDocuments] =
    useState<ManagedDocument[]>([]);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [dragging, setDragging] = useState(false);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");

  const [stage, setStage] =
    useState<PipelineStage>("idle");

  const [activeFilename, setActiveFilename] =
    useState("");

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [preview, setPreview] = useState<{
    filename: string;
    url: string;
  } | null>(null);

  const fileInput = useRef<HTMLInputElement>(null);
  const operationLock = useRef(false);

 
const refreshDocuments = useCallback(async () => {
  setLoading(true);

  try {
    const result = await loadManagedDocuments();
    setDocuments(result);
  } catch (error) {
    setError(
      error instanceof Error
        ? error.message
        : "Unable to load documents."
    );
  } finally {
    setLoading(false);
  }
}, []);

useEffect(() => {
  let active = true;

  loadManagedDocuments()
    .then((result) => {
      if (active) {
        setDocuments(result);
      }
    })
    .catch((error: unknown) => {
      if (active) {
        setError(
          error instanceof Error
            ? error.message
            : "Unable to load documents."
        );
      }
    })
    .finally(() => {
      if (active) {
        setLoading(false);
      }
    });

  return () => {
    active = false;
  };
}, []);


  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview.url);
      }
    };
  }, [preview]);

  async function handleUpload(file: File) {
    if (!isAdmin || operationLock.current) {
      return;
    }

    setError("");
    setSuccess("");

    const extension = file.name
      .split(".")
      .pop()
      ?.toLowerCase();

    if (extension !== "pdf" && extension !== "docx") {
      setError("Only PDF and DOCX files are supported.");
      return;
    }

    if (file.size === 0) {
      setError("The selected file is empty.");
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setError(`File size must not exceed ${MAX_FILE_SIZE_MB} MB.`);
      return;
    }

    operationLock.current = true;
    setBusy(true);
    setActiveFilename(file.name);
    setStage("uploading");

    try {
      const response = await uploadDocument(file);

      await prepareDocumentForAI(
        response.document.id,
        setStage
      );

      setSuccess(
        `${file.name} is ready for AI queries.`
      );
    } catch (error) {
      setStage("failed");

      setError(
        error instanceof Error
          ? error.message
          : "Document upload or preparation failed."
      );
    } finally {
      await refreshDocuments();

      operationLock.current = false;
      setBusy(false);

      if (fileInput.current) {
        fileInput.current.value = "";
      }
    }
  }

  async function handlePrepare(
    document: ManagedDocument
  ) {
    if (!isAdmin || operationLock.current) {
      return;
    }

    operationLock.current = true;
    setBusy(true);
    setError("");
    setSuccess("");
    setActiveFilename(document.filename);
    setStage("idle");

    try {
      await prepareDocumentForAI(
        document.id,
        setStage
      );

      setSuccess(
        `${document.filename} is ready for AI queries.`
      );
    } catch (error) {
      setStage("failed");

      setError(
        error instanceof Error
          ? error.message
          : "Document preparation failed."
      );
    } finally {
      await refreshDocuments();

      operationLock.current = false;
      setBusy(false);
    }
  }

  async function handleDelete(
    document: ManagedDocument
  ) {
    if (!isAdmin || operationLock.current) {
      return;
    }

    const confirmed = window.confirm(
      `Delete "${document.filename}" permanently?`
    );

    if (!confirmed) {
      return;
    }

    operationLock.current = true;
    setBusy(true);
    setError("");
    setSuccess("");
    setStage("idle");

    try {
      await deleteDocument(document.id);

      setSuccess(
        `${document.filename} was deleted.`
      );
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to delete document."
      );
    } finally {
      await refreshDocuments();

      operationLock.current = false;
      setBusy(false);
    }
  }

  async function handleView(
    document: ManagedDocument,
    download = false
  ) {
    setError("");

    try {
      const blob = await getDocumentFile(document.id);

const isPDF = document.filename
  .toLowerCase()
  .trim()
  .endsWith(".pdf");

const previewBlob = isPDF
  ? new Blob([blob], { type: "application/pdf" })
  : blob;

const url = URL.createObjectURL(previewBlob);

      if (download || !isPDF) {
        const link = window.document.createElement("a");

        link.href = url;
        link.download = document.filename;

        window.document.body.appendChild(link);
        link.click();
        link.remove();

        window.setTimeout(() => {
          URL.revokeObjectURL(url);
        }, 30000);

        return;
      }

      setPreview({
        filename: document.filename,
        url,
      });
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to open document."
      );
    }
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);

    if (!isAdmin || busy) {
      return;
    }

    const file = event.dataTransfer.files[0];

    if (file) {
      void handleUpload(file);
    }
  }

  const readyCount =
    documents.filter(isAIReady).length;

  const totalStorage = documents.reduce(
    (total, document) => total + document.file_size,
    0
  );

  const filteredDocuments = documents.filter(
    (document) => {
      const matchesSearch = document.filename
        .toLowerCase()
        .includes(search.toLowerCase().trim());

      const matchesFilter =
        filter === "all" ||
        (filter === "ready" && isAIReady(document)) ||
        (filter === "not-ready" && !isAIReady(document)) ||
        (filter === "failed" &&
          document.status === "failed");

      return matchesSearch && matchesFilter;
    }
  );

  const statistics = [
    {
      label: "Total documents",
      value: documents.length,
      icon: Files,
      color: "text-indigo-400",
    },
    {
      label: "AI ready",
      value: readyCount,
      icon: CheckCircle2,
      color: "text-emerald-400",
    },
    {
      label: "Needs preparation",
      value: documents.length - readyCount,
      icon: Clock3,
      color: "text-amber-400",
    },
    {
      label: "Storage used",
      value: formatFileSize(totalStorage),
      icon: HardDrive,
      color: "text-blue-400",
    },
  ];

  return (
    <div className="mx-auto w-full max-w-7xl p-5 md:p-8">

      {/* Page heading */}

      <div className="mb-8 flex flex-wrap items-center
      justify-between gap-4">

        <div>
          <h1 className="text-3xl font-bold
          tracking-tight text-white">
            Documents
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Manage your organization&apos;s knowledge base.
          </p>
        </div>

        <div className="flex items-center gap-2">

          <button
            onClick={() => void refreshDocuments()}
            disabled={loading || busy}
            className="flex items-center gap-2 rounded-xl
            border border-slate-700 px-4 py-2.5
            text-sm hover:bg-slate-800"
          >
            <RefreshCw
              size={17}
              className={loading ? "animate-spin" : ""}
            />
            Refresh
          </button>

          {isAdmin && (
            <button
              disabled={busy}
              onClick={() => fileInput.current?.click()}
              className="flex items-center gap-2
              rounded-xl bg-indigo-600 px-4 py-2.5
              text-sm font-semibold hover:bg-indigo-500"
            >
              <UploadCloud size={18} />
              Upload document
            </button>
          )}

        </div>
      </div>

      {/* Statistics */}

      <div className="mb-7 grid grid-cols-2
      gap-3 xl:grid-cols-4">

        {statistics.map((item) => (
          <div
            key={item.label}
            className="rounded-2xl border border-slate-800
            bg-[#111827] p-5"
          >
            <item.icon
              size={23}
              className={item.color}
            />

            <p className="mt-4 text-2xl font-bold text-white">
              {loading ? "—" : item.value}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              {item.label}
            </p>
          </div>
        ))}

      </div>

      {/* Notifications */}

      {error && (
        <div role="alert" className="mb-5 flex items-start
        gap-3 rounded-xl border border-red-500/30
        bg-red-500/10 p-4 text-sm text-red-300">

          <AlertCircle size={19} className="shrink-0" />

          <span className="flex-1">{error}</span>

          <button
            aria-label="Dismiss error"
            onClick={() => setError("")}
          >
            <X size={17} />
          </button>

        </div>
      )}

      {success && (
        <div role="status" className="mb-5 flex items-start
        gap-3 rounded-xl border border-emerald-500/30
        bg-emerald-500/10 p-4 text-sm text-emerald-300">

          <CheckCircle2 size={19} className="shrink-0" />

          <span className="flex-1">{success}</span>

          <button
            aria-label="Dismiss notification"
            onClick={() => setSuccess("")}
          >
            <X size={17} />
          </button>

        </div>
      )}

      {/* Upload zone */}

      {isAdmin ? (
        <div
          onDragOver={(event) => {
            event.preventDefault();

            if (!busy) {
              setDragging(true);
            }
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          className={`mb-7 rounded-2xl border-2 border-dashed
          p-8 text-center transition-colors
          ${
            dragging
              ? "border-indigo-400 bg-indigo-500/10"
              : "border-slate-700 bg-[#111827]"
          }`}
        >

          <input
            ref={fileInput}
            type="file"
            accept=".pdf,.docx"
            className="hidden"
            disabled={busy}
            onChange={(event) => {
              const file = event.target.files?.[0];

              if (file) {
                void handleUpload(file);
              }

              event.target.value = "";
            }}
          />

          <div className="mx-auto mb-4 flex h-14 w-14
          items-center justify-center rounded-2xl
          bg-indigo-500/10">

            <UploadCloud
              size={29}
              className="text-indigo-400"
            />

          </div>

          <h2 className="font-semibold text-white">
            Drag and drop your document
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            PDF or DOCX · Maximum {MAX_FILE_SIZE_MB} MB per file
          </p>

          {IS_CLOUD && (
            <p className="mx-auto mt-3 max-w-lg text-sm text-amber-300">
              Public demo: upload only public or synthetic documents.
              Never upload confidential or personal information.
              Document text and questions may be processed by external AI providers.
            </p>
          )}

          <button
            disabled={busy}
            onClick={() => fileInput.current?.click()}
            className="mt-5 rounded-lg border border-slate-700
            bg-slate-800 px-5 py-2.5 text-sm
            hover:bg-slate-700"
          >
            Browse files
          </button>

        </div>
      ) : (
        <div className="mb-7 flex items-center gap-3
        rounded-xl border border-slate-800
        bg-[#111827] p-4 text-sm text-slate-400">

          <ShieldCheck
            size={20}
            className="shrink-0 text-indigo-400"
          />

          You have read-only document access.
          Contact your organization administrator to upload
          or manage documents.

        </div>
      )}

      {/* Processing pipeline */}

      {stage !== "idle" && (
        <div className="mb-7 rounded-2xl border
        border-slate-800 bg-[#111827] p-5">

          <div className="flex items-center gap-3">

            {stage === "completed" ? (
              <CheckCircle2
                size={23}
                className="text-emerald-400"
              />
            ) : stage === "failed" ? (
              <AlertCircle
                size={23}
                className="text-red-400"
              />
            ) : (
              <LoaderCircle
                size={23}
                className="animate-spin text-indigo-400"
              />
            )}

            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold">
                {activeFilename}
              </p>

              <p className="mt-1 text-xs text-slate-400">
                {pipelineLabels[stage]}
              </p>
            </div>

            {!busy && (
              <button
                aria-label="Dismiss progress"
                onClick={() => setStage("idle")}
              >
                <X size={18} />
              </button>
            )}

          </div>

          {stage !== "failed" && (
            <>
              <div className="mt-5 h-2 overflow-hidden
              rounded-full bg-slate-800">

                <div
                  className={`h-full rounded-full
                  transition-all duration-500
                  ${
                    stage === "completed"
                      ? "bg-emerald-500"
                      : "bg-indigo-500"
                  }`}
                  style={{
                    width: `${pipelineProgress[stage]}%`,
                  }}
                />

              </div>

              <p className="mt-2 text-xs text-slate-500">
                Stage-based progress
              </p>
            </>
          )}

        </div>
      )}

      {/* Search and filter */}

      <div className="mb-5 flex flex-wrap gap-3">

        <div className="flex min-w-48 flex-1 items-center
        gap-3 rounded-xl border border-slate-800
        bg-[#111827] px-4">

          <Search size={18} className="text-slate-500" />

          <input
            aria-label="Search documents"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search documents..."
            className="w-full bg-transparent py-3
            text-sm outline-none"
          />

        </div>

        <select
          aria-label="Filter document status"
          value={filter}
          onChange={(event) => setFilter(event.target.value)}
          className="rounded-xl border border-slate-800
          bg-[#111827] px-4 py-3 text-sm outline-none"
        >
          <option value="all">All statuses</option>
          <option value="ready">AI ready</option>
          <option value="not-ready">Not ready</option>
          <option value="failed">Failed</option>
        </select>

      </div>

      {/* Document table */}

      <div className="overflow-hidden rounded-2xl
      border border-slate-800 bg-[#111827]">

        {loading ? (
          <div className="flex items-center justify-center
          gap-3 p-16 text-sm text-slate-400">

            <LoaderCircle
              size={22}
              className="animate-spin text-indigo-400"
            />

            Loading documents...

          </div>
        ) : filteredDocuments.length === 0 ? (
          <div className="p-16 text-center">

            <Files
              size={42}
              className="mx-auto mb-4 text-slate-600"
            />

            <h3 className="font-semibold">
              {documents.length === 0
                ? "No documents yet"
                : "No matching documents"}
            </h3>

            <p className="mt-2 text-sm text-slate-500">
              {documents.length === 0
                ? "Upload your first document to build your knowledge base."
                : "Try another search or status filter."}
            </p>

          </div>
        ) : (
          <div className="overflow-x-auto">

            <table className="w-full text-left text-sm">

              <thead className="border-b border-slate-800
              bg-slate-800/30 text-xs text-slate-400">

                <tr>
                  <th className="px-5 py-4 font-medium">
                    Document
                  </th>
                  <th className="px-5 py-4 font-medium">
                    Status
                  </th>
                  <th className="px-5 py-4 font-medium">
                    Size
                  </th>
                  <th className="px-5 py-4 font-medium">
                    Chunks
                  </th>
                  <th className="px-5 py-4 font-medium">
                    Uploaded
                  </th>
                  <th className="px-5 py-4 font-medium">
                    Actions
                  </th>
                </tr>

              </thead>

              <tbody className="divide-y divide-slate-800">

                {filteredDocuments.map((document) => {
                  const status = getStatus(document);

                  return (
                    <tr
                      key={document.id}
                      className="hover:bg-slate-800/20"
                    >

                      <td className="px-5 py-4">
                        <div className="flex min-w-48
                        items-center gap-3">

                          <div className="rounded-lg
                          bg-indigo-500/10 p-2.5">

                            <FileText
                              size={21}
                              className="text-indigo-400"
                            />

                          </div>

                          <div className="min-w-0">
                            <p
                              title={document.filename}
                              className="max-w-64 truncate
                              font-medium text-slate-200"
                            >
                              {document.filename}
                            </p>

                            <p className="mt-1 text-xs
                            text-slate-500">
                              ID: {document.id}
                              {document.page_count !== null
                                ? ` · ${document.page_count} pages`
                                : ""}
                            </p>
                          </div>

                        </div>
                      </td>

                      <td className="whitespace-nowrap px-5 py-4">

                        <span className={`inline-flex rounded-full
                        px-2.5 py-1 text-xs ${status.className}`}>
                          {status.label}
                        </span>

                      </td>

                      <td className="whitespace-nowrap
                      px-5 py-4 text-slate-400">
                        {formatFileSize(document.file_size)}
                      </td>

                      <td className="px-5 py-4 text-slate-400">
                        {document.embedding?.total_chunks ?? "—"}
                      </td>

                      <td className="whitespace-nowrap
                      px-5 py-4 text-slate-400">
                        {formatDate(document.created_at)}
                      </td>

                      <td className="px-5 py-4">

                        <div className="flex items-center gap-2">

                          <button
                            title="View document"
                            aria-label={`View ${document.filename}`}
                            onClick={() =>
                              void handleView(document)
                            }
                            className="rounded-lg p-2
                            text-slate-400 hover:bg-slate-700
                            hover:text-white"
                          >
                            <Eye size={17} />
                          </button>

                          <button
                            title="Download document"
                            aria-label={`Download ${document.filename}`}
                            onClick={() =>
                              void handleView(document, true)
                            }
                            className="rounded-lg p-2
                            text-slate-400 hover:bg-slate-700
                            hover:text-white"
                          >
                            <Download size={17} />
                          </button>

                          {isAdmin &&
                            !isAIReady(document) &&
                            document.status !== "processing" && (
                              <button
                                disabled={busy}
                                title="Prepare document for AI"
                                aria-label={`Prepare ${document.filename}`}
                                onClick={() =>
                                  void handlePrepare(document)
                                }
                                className="rounded-lg p-2
                                text-indigo-400
                                hover:bg-indigo-500/10"
                              >
                                <BrainCircuit size={18} />
                              </button>
                            )}

                          {isAdmin && (
                            <button
                              disabled={
                                busy ||
                                document.status === "processing"
                              }
                              title="Delete document"
                              aria-label={`Delete ${document.filename}`}
                              onClick={() =>
                                void handleDelete(document)
                              }
                              className="rounded-lg p-2
                              text-slate-400
                              hover:bg-red-500/10
                              hover:text-red-400"
                            >
                              <Trash2 size={17} />
                            </button>
                          )}

                        </div>

                      </td>

                    </tr>
                  );
                })}

              </tbody>

            </table>

          </div>
        )}

        <div className="border-t border-slate-800
        px-5 py-3 text-xs text-slate-500">
          Showing {filteredDocuments.length} of{" "}
          {documents.length} documents
        </div>

      </div>

      {/* PDF preview */}

      {preview && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Document preview"
          className="fixed inset-0 z-50 flex items-center
          justify-center bg-black/80 p-4 md:p-8"
        >

          <div className="flex h-[90vh] w-full max-w-6xl
          flex-col overflow-hidden rounded-2xl
          border border-slate-700 bg-[#111827]">

            <div className="flex items-center gap-3
            border-b border-slate-800 p-4">

              <FileText
                size={22}
                className="shrink-0 text-indigo-400"
              />

              <p className="min-w-0 flex-1 truncate
              text-sm font-semibold">
                {preview.filename}
              </p>

              <button
                aria-label="Close document preview"
                onClick={() => setPreview(null)}
                className="rounded-lg p-2
                hover:bg-slate-700"
              >
                <X size={22} />
              </button>

            </div>

            <iframe
              src={preview.url}
              title={preview.filename}
              className="w-full flex-1 bg-white"
            />

          </div>

        </div>
      )}

    </div>
  );
}
