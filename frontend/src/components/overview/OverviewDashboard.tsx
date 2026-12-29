
"use client";

import { AI_PROVIDER_LABEL } from "@/lib/config";
import { useEffect, useState } from "react";

import {
  Files,
  CheckCircle2,
  Database,
  MessageSquare,
  HardDrive,
  RefreshCw,
  UploadCloud,
  Search,
  Cpu,
  Server,
  FileText,
  ArrowRight,
  AlertCircle,
  LoaderCircle,
  Circle,
} from "lucide-react";

import { useAuth } from "@/context/AuthContext";
import { API_URL, apiFetch } from "@/lib/api";
import { loadManagedDocuments } from "@/lib/documents";
import { listConversations } from "@/lib/chat";

import type {
  ManagedDocument,
} from "@/types/documents";

import type {
  Conversation,
} from "@/types/chat";

interface LLMHealth {
  status: string;
  provider: string;
  model: string;
  model_available: boolean;
}

interface OverviewData {
  documents: ManagedDocument[];
  conversations: Conversation[];
  backendOnline: boolean;
  databaseOnline: boolean;
  llm: LLMHealth | null;
}

interface OverviewDashboardProps {
  onNavigate: (page: string) => void;
}

async function checkHealth(
  path: string
): Promise<boolean> {
  try {
    const baseUrl = API_URL.replace(
      /\/api\/v1\/?$/,
      ""
    );

    const response = await fetch(
      `${baseUrl}${path}`,
      {
        cache: "no-store",
        signal: AbortSignal.timeout(5000),
      }
    );

    return response.ok;
  } catch {
    return false;
  }
}

async function loadOverview(): Promise<OverviewData> {
  const [
    documents,
    conversations,
    backendOnline,
    databaseOnline,
    llm,
  ] = await Promise.all([
    loadManagedDocuments(),
    listConversations(),
    checkHealth("/health"),
    checkHealth("/health/db"),
    apiFetch<LLMHealth>("/llm/health")
      .catch(() => null),
  ]);

  return {
    documents,
    conversations,
    backendOnline,
    databaseOnline,
    llm,
  };
}

function formatStorage(bytes: number): string {
  if (bytes === 0) {
    return "0 B";
  }

  if (bytes < 1024) {
    return `${bytes} B`;
  }

  if (bytes < 1024 ** 2) {
    return `${(bytes / 1024).toFixed(2)} KB`;
  }

  if (bytes < 1024 ** 3) {
    return `${(bytes / 1024 ** 2).toFixed(2)} MB`;
  }

  return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
}

function isReady(document: ManagedDocument) {
  return (
    document.status === "completed" &&
    document.embedding?.is_ready === true &&
    document.embedding.total_chunks > 0
  );
}

function getErrorMessage(error: unknown) {
  return error instanceof Error
    ? error.message
    : "Unable to load workspace overview.";
}

export default function OverviewDashboard({
  onNavigate,
}: OverviewDashboardProps) {
  const { user } = useAuth();

  const [data, setData] =
    useState<OverviewData | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [lastUpdated, setLastUpdated] =
    useState("");

  useEffect(() => {
    let active = true;

    loadOverview()
      .then((result) => {
        if (!active) {
          return;
        }

        setData(result);

        setLastUpdated(
          new Date().toLocaleTimeString()
        );
      })
      .catch((error: unknown) => {
        if (active) {
          setError(getErrorMessage(error));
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

  async function refresh() {
    if (loading) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await loadOverview();

      setData(result);

      setLastUpdated(
        new Date().toLocaleTimeString()
      );
    } catch (error) {
      setError(getErrorMessage(error));
    } finally {
      setLoading(false);
    }
  }

  const documents = data?.documents ?? [];

  const conversations =
    data?.conversations ?? [];

  const readyCount =
    documents.filter(isReady).length;

  const totalChunks = documents.reduce(
    (total, document) =>
      total +
      (document.embedding?.total_chunks ?? 0),
    0
  );

  const totalEmbeddings = documents.reduce(
    (total, document) =>
      total +
      (document.embedding?.embedded_chunks ?? 0),
    0
  );

  const unknownIndexStatus = documents.filter(
    (document) =>
      document.status === "completed" &&
      document.embedding === null
  ).length;

  const storage = documents.reduce(
    (total, document) =>
      total + document.file_size,
    0
  );

  const readiness = documents.length
    ? (readyCount / documents.length) * 100
    : 0;

  const statistics = [
    {
      label: "Total documents",
      value: documents.length,
      icon: Files,
      color: "text-indigo-400",
    },
    {
      label: "AI-ready documents",
      value: readyCount,
      icon: CheckCircle2,
      color: "text-emerald-400",
    },
    {
      label: "Document chunks",
      value: totalChunks,
      icon: Database,
      color: "text-blue-400",
    },
    {
      label: "My conversations",
      value: conversations.length,
      icon: MessageSquare,
      color: "text-purple-400",
    },
    {
      label: "Indexed embeddings",
      value: totalEmbeddings,
      icon: Cpu,
      color: "text-cyan-400",
    },
    {
      label: "Document storage",
      value: formatStorage(storage),
      icon: HardDrive,
      color: "text-amber-400",
    },
  ];

  const services = [
    {
      name: "FastAPI backend",
      online: data?.backendOnline ?? false,
      icon: Server,
    },
    {
      name: "PostgreSQL database",
      online: data?.databaseOnline ?? false,
      icon: Database,
    },
    {
      name: AI_PROVIDER_LABEL,
      online: data?.llm?.status === "healthy",
      icon: Cpu,
    },
    {
      name: data?.llm?.model || "AI model",
      online: data?.llm?.model_available ?? false,
      icon: CheckCircle2,
    },
  ];

  const recentDocuments = [...documents]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() -
        new Date(a.created_at).getTime()
    )
    .slice(0, 5);

  const quickActions = [
    {
      title:
        user?.role === "admin"
          ? "Manage documents"
          : "Browse documents",
      description:
        "Explore your knowledge base",
      icon: UploadCloud,
      page: "Documents",
    },
    {
      title: "Ask AI assistant",
      description:
        "Get document-grounded answers",
      icon: MessageSquare,
      page: "AI Assistant",
    },
    {
      title: "Semantic search",
      description:
        "Find relevant document passages",
      icon: Search,
      page: "Search",
    },
  ];

  return (
    <div className="mx-auto w-full
      max-w-7xl p-5 md:p-8">

      {/* Dashboard header */}

      <div className="mb-8 flex flex-wrap
        items-center justify-between gap-4">

        <div>

          <p className="mb-2 text-xs
            font-medium text-indigo-400">
            ORGANIZATION {user?.organization_id}
          </p>

          <h1 className="text-3xl font-bold
            tracking-tight text-white">
            Workspace overview
          </h1>

          <p className="mt-2 text-sm
            text-slate-400">
            Welcome back, {user?.name}.
          </p>

        </div>

        <div className="text-right">

          <button
            type="button"
            disabled={loading}
            onClick={() => void refresh()}
            className="flex items-center
              gap-2 rounded-xl border
              border-slate-700 px-4 py-2.5
              text-sm hover:bg-slate-800
              disabled:cursor-not-allowed
              disabled:opacity-50"
          >

            <RefreshCw
              size={17}
              className={
                loading ? "animate-spin" : ""
              }
            />

            Refresh

          </button>

          {lastUpdated && (
            <p className="mt-2 text-[10px]
              text-slate-500">
              Updated {lastUpdated}
            </p>
          )}

        </div>

      </div>

      {/* Error notification */}

      {error && (
        <div
          role="alert"
          className="mb-6 flex items-start
            gap-3 rounded-xl border
            border-red-500/30
            bg-red-500/10 p-4 text-sm
            text-red-300"
        >

          <AlertCircle
            size={19}
            className="shrink-0"
          />

          <div>
            {error}

            {data && (
              <p className="mt-2 text-xs">
                Showing the last successfully
                loaded statistics.
              </p>
            )}
          </div>

        </div>
      )}

      {/* Loading and empty states */}

      {loading && !data ? (
        <div className="flex items-center
          justify-center gap-3 p-20
          text-sm text-slate-400">

          <LoaderCircle
            size={25}
            className="animate-spin
              text-indigo-400"
          />

          Loading workspace statistics...

        </div>
      ) : !data ? (
        <div className="rounded-xl border
          border-slate-800 p-10 text-center
          text-sm text-slate-400">

          Workspace statistics are unavailable.
          Try refreshing the dashboard.

        </div>
      ) : (
        <>

          {/* Statistics cards */}

          <div className="grid grid-cols-2
            gap-3 lg:grid-cols-3">

            {statistics.map((item) => (
              <div
                key={item.label}
                className="rounded-2xl border
                  border-slate-800
                  bg-[#111827] p-5
                  transition-colors
                  hover:border-slate-700"
              >

                <item.icon
                  size={24}
                  className={item.color}
                />

                <p className="mt-4 text-2xl
                  font-bold text-white
                  md:text-3xl">
                  {item.value}
                </p>

                <p className="mt-2 text-xs
                  text-slate-400">
                  {item.label}
                </p>

              </div>
            ))}

          </div>

          {unknownIndexStatus > 0 && (
            <p className="mt-3 text-xs
              text-amber-400">

              Index statistics are incomplete
              for {unknownIndexStatus} document(s).

            </p>
          )}

          {/* Knowledge base readiness */}

          <div className="mt-6 rounded-2xl
            border border-slate-800
            bg-[#111827] p-6">

            <h2 className="font-semibold
              text-white">
              Knowledge base readiness
            </h2>

            <div className="mt-5 flex
              items-end justify-between gap-3">

              <p className="text-4xl
                font-bold text-white">
                {readiness.toFixed(1)}%
              </p>

              <p className="text-xs
                text-slate-400">

                {readyCount} of {documents.length}
                {" "}documents ready

              </p>

            </div>

            <div
              role="progressbar"
              aria-label="Knowledge base readiness"
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={readiness}
              className="mt-5 h-3
                overflow-hidden rounded-full
                bg-slate-800"
            >

              <div
                className="h-full rounded-full
                  bg-indigo-500
                  transition-all duration-500"
                style={{
                  width: `${readiness}%`,
                }}
              />

            </div>

            <div className="mt-4 flex
              flex-wrap gap-5 text-xs">

              <span className="flex
                items-center gap-2
                text-slate-400">

                <span className="h-2 w-2
                  rounded-full bg-indigo-500" />

                {readyCount} AI ready

              </span>

              <span className="flex
                items-center gap-2
                text-slate-400">

                <span className="h-2 w-2
                  rounded-full bg-slate-600" />

                {documents.length - readyCount}
                {" "}not confirmed ready

              </span>

            </div>

          </div>

          {/* System health and quick actions */}

          <div className="mt-6 grid
            gap-5 lg:grid-cols-2">

            {/* System health */}

            <div className="rounded-2xl
              border border-slate-800
              bg-[#111827] p-5">

              <h2 className="mb-5
                font-semibold text-white">
                System health
              </h2>

              <div className="space-y-4">

                {services.map((service) => (
                  <div
                    key={service.name}
                    className="flex items-center
                      gap-3"
                  >

                    <service.icon
                      size={18}
                      className="text-slate-500"
                    />

                    <span className="flex-1
                      text-sm text-slate-300">

                      {service.name}

                    </span>

                    <span className={`flex
                      items-center gap-1.5 text-xs
                      ${
                        service.online
                          ? "text-emerald-400"
                          : "text-amber-400"
                      }`}>

                      <Circle
                        size={8}
                        fill="currentColor"
                      />

                      {service.online
                        ? "Available"
                        : "Check service"}

                    </span>

                  </div>
                ))}

              </div>

              <p className="mt-5 border-t
                border-slate-800 pt-4
                text-[11px] text-slate-500">

                Status checked on page load
                and manual refresh.

              </p>

            </div>

            {/* Quick actions */}

            <div className="rounded-2xl
              border border-slate-800
              bg-[#111827] p-5">

              <h2 className="mb-4
                font-semibold text-white">
                Quick actions
              </h2>

              <div className="space-y-2">

                {quickActions.map((action) => (
                  <button
                    type="button"
                    key={action.page}
                    onClick={() =>
                      onNavigate(action.page)
                    }
                    className="flex w-full
                      items-center gap-3
                      rounded-xl border
                      border-slate-800 p-3
                      text-left
                      hover:border-indigo-500/30
                      hover:bg-slate-800"
                  >

                    <action.icon
                      size={21}
                      className="shrink-0
                        text-indigo-400"
                    />

                    <div className="flex-1">

                      <p className="text-sm
                        font-medium">
                        {action.title}
                      </p>

                      <p className="mt-1 text-xs
                        text-slate-500">
                        {action.description}
                      </p>

                    </div>

                    <ArrowRight
                      size={17}
                      className="text-slate-500"
                    />

                  </button>
                ))}

              </div>

            </div>

          </div>

          {/* Recent documents */}

          <div className="mt-6 rounded-2xl
            border border-slate-800
            bg-[#111827] p-5">

            <div className="mb-4 flex
              items-center justify-between">

              <h2 className="font-semibold
                text-white">
                Recent documents
              </h2>

              <button
                type="button"
                onClick={() =>
                  onNavigate("Documents")
                }
                className="text-xs
                  text-indigo-400
                  hover:text-indigo-300"
              >

                View all

              </button>

            </div>

            {recentDocuments.length === 0 ? (
              <p className="py-6 text-center
                text-sm text-slate-500">

                No documents uploaded yet.

              </p>
            ) : (
              <div className="divide-y
                divide-slate-800">

                {recentDocuments.map(
                  (document) => (
                    <div
                      key={document.id}
                      className="flex items-center
                        gap-3 py-4"
                    >

                      <div className="rounded-lg
                        bg-indigo-500/10 p-2">

                        <FileText
                          size={20}
                          className="shrink-0
                            text-indigo-400"
                        />

                      </div>

                      <div className="min-w-0
                        flex-1">

                        <p
                          title={document.filename}
                          className="truncate
                            text-sm font-medium"
                        >

                          {document.filename}

                        </p>

                        <p className="mt-1
                          text-xs text-slate-500">

                          {new Date(
                            document.created_at
                          ).toLocaleDateString(
                            "en-IN"
                          )}

                          {" · "}

                          {formatStorage(
                            document.file_size
                          )}

                        </p>

                      </div>

                      <span className={`rounded-full
                        px-2.5 py-1 text-xs
                        ${
                          isReady(document)
                            ? "bg-emerald-500/10 text-emerald-400"
                            : document.status === "failed"
                              ? "bg-red-500/10 text-red-400"
                              : "bg-amber-500/10 text-amber-400"
                        }`}>

                        {isReady(document)
                          ? "AI ready"
                          : document.status === "completed"
                            ? "Needs index check"
                            : document.status}

                      </span>

                    </div>
                  )
                )}

              </div>
            )}

          </div>

          {/* Footer */}

          <div className="mt-6 pb-4
            text-center text-xs text-slate-600">

            Knowledge AI · Private workspace
            · Local intelligence

          </div>

        </>
      )}

    </div>
  );
}
