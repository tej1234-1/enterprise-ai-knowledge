
"use client";

import { AI_LABEL } from "@/lib/config";
import { useEffect, useState } from "react";

import {
  Settings,
  UserRound,
  Building2,
  ShieldCheck,
  Cpu,
  Server,
  RefreshCw,
  LogOut,
  AlertCircle,
  CheckCircle2,
  LoaderCircle,
  Info,
} from "lucide-react";

import { useAuth } from "@/context/AuthContext";
import { API_URL, apiFetch } from "@/lib/api";


interface LLMHealth {
  status: string;
  provider: string;
  model: string;
  model_available: boolean;
}


interface InformationRowProps {
  label: string;
  value: string | number;
}


function InformationRow({
  label,
  value,
}: InformationRowProps) {
  return (
    <div className="flex flex-wrap items-center
      justify-between gap-3 border-b
      border-slate-800 py-3 last:border-b-0">

      <span className="text-sm text-slate-400">
        {label}
      </span>

      <span className="max-w-full break-all
        text-right text-sm font-medium
        text-slate-200">
        {value}
      </span>

    </div>
  );
}


function getErrorMessage(error: unknown) {
  return error instanceof Error
    ? error.message
    : "Unable to retrieve AI service information.";
}


export default function SettingsPage() {
  const { user, logout } = useAuth();

  const [health, setHealth] =
    useState<LLMHealth | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [lastChecked, setLastChecked] =
    useState("");


  // Retrieve actual AI configuration

  useEffect(() => {
    let active = true;

    apiFetch<LLMHealth>("/llm/health")
      .then((result) => {
        if (!active) {
          return;
        }

        setHealth(result);

        setLastChecked(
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


  // Refresh model and service status

  async function refreshHealth() {
    if (loading) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result =
        await apiFetch<LLMHealth>(
          "/llm/health"
        );

      setHealth(result);

      setLastChecked(
        new Date().toLocaleTimeString()
      );

    } catch (error) {
      setHealth(null);
      setError(getErrorMessage(error));

    } finally {
      setLoading(false);
    }
  }


  // Confirm before ending the session

  function handleLogout() {
    const confirmed = window.confirm(
      "Are you sure you want to sign out?"
    );

    if (confirmed) {
      logout();
    }
  }


  const securityFeatures = [
    {
      title: "JWT authentication",
      description:
        "Protected API endpoints require a valid access token.",
    },
    {
      title: "Role-based access control",
      description:
        "Administrative operations require the administrator role.",
    },
    {
      title: "Organization-scoped documents",
      description:
        "Document access and retrieval are restricted to your organization.",
    },
    {
      title: "User-scoped conversations",
      description:
        "Saved conversations are restricted to their owner and organization.",
    },
  ];


  return (
    <div className="mx-auto w-full
      max-w-5xl p-5 md:p-8">

      {/* Page header */}

      <div className="mb-8">

        <div className="mb-4 inline-flex
          rounded-xl bg-indigo-500/10 p-3">

          <Settings
            size={27}
            className="text-indigo-400"
          />

        </div>

        <h1 className="text-3xl font-bold
          tracking-tight text-white">

          Settings

        </h1>

        <p className="mt-2 text-sm
          text-slate-400">

          View your account, workspace and
          AI configuration.

        </p>

      </div>


      {/* Account information */}

      <section className="mb-6 rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-5 flex
          items-center gap-3">

          <UserRound
            size={21}
            className="text-indigo-400"
          />

          <h2 className="font-semibold
            text-white">

            Account information

          </h2>

        </div>

        <div className="mb-5 flex
          items-center gap-4 rounded-xl
          border border-slate-800
          bg-[#0b101a] p-4">

          <div className="flex h-14 w-14
            shrink-0 items-center
            justify-center rounded-full
            bg-indigo-500/15">

            <UserRound
              size={29}
              className="text-indigo-400"
            />

          </div>

          <div className="min-w-0">

            <p className="truncate
              font-semibold text-white">

              {user?.name ?? "Unknown user"}

            </p>

            <p className="mt-1 break-all
              text-xs text-slate-400">

              {user?.email ?? "Unavailable"}

            </p>

          </div>

        </div>

        <InformationRow
          label="User ID"
          value={user?.id ?? "Unavailable"}
        />

        <InformationRow
          label="Account role"
          value={
            user?.role === "admin"
              ? "Administrator"
              : user?.role === "member"
                ? "Member"
                : "Unavailable"
          }
        />

        <InformationRow
          label="Account status"
          value={
            user
              ? user.is_active
                ? "Active"
                : "Inactive"
              : "Unavailable"
          }
        />

        <p className="mt-4 text-xs
          text-slate-500">

          Account information is read-only
          and retrieved from the authenticated
          user profile.

        </p>

      </section>


      {/* Workspace information */}

      <section className="mb-6 rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-4 flex
          items-center gap-3">

          <Building2
            size={21}
            className="text-indigo-400"
          />

          <h2 className="font-semibold
            text-white">

            Workspace information

          </h2>

        </div>

        <InformationRow
          label="Organization ID"
          value={
            user?.organization_id ??
            "Unavailable"
          }
        />

        <InformationRow
          label="Workspace type"
          value="Organization workspace"
        />

        <InformationRow
          label="Document access"
          value="Organization scoped"
        />

        <InformationRow
          label="Conversation access"
          value="User scoped"
        />

      </section>


      {/* AI configuration */}

      <section className="mb-6 rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-5 flex
          flex-wrap items-center
          justify-between gap-3">

          <div className="flex
            items-center gap-3">

            <Cpu
              size={21}
              className="text-indigo-400"
            />

            <h2 className="font-semibold
              text-white">

              AI configuration

            </h2>

          </div>

          <button
            type="button"
            onClick={() => void refreshHealth()}
            disabled={loading}
            className="flex items-center
              gap-2 rounded-lg border
              border-slate-700 px-3 py-2
              text-xs text-slate-300
              hover:bg-slate-800
              disabled:opacity-50"
          >

            <RefreshCw
              size={15}
              className={
                loading ? "animate-spin" : ""
              }
            />

            Refresh

          </button>

        </div>


        {error && (
          <div
            role="alert"
            className="mb-4 flex items-start
              gap-3 rounded-lg border
              border-red-500/30
              bg-red-500/10 p-3
              text-xs text-red-300"
          >

            <AlertCircle
              size={17}
              className="shrink-0"
            />

            {error}

          </div>
        )}


        {loading && !health ? (

          <div className="flex items-center
            justify-center gap-3 p-8
            text-sm text-slate-400">

            <LoaderCircle
              size={22}
              className="animate-spin
                text-indigo-400"
            />

            Checking AI service...

          </div>

        ) : (

          <>

            <InformationRow
              label="AI provider"
              value={
                health?.provider ??
                "Unavailable"
              }
            />

            <InformationRow
              label="Generation model"
              value={
                health?.model ??
                "Unavailable"
              }
            />

            <InformationRow
              label="Service status"
              value={
                health?.status ??
                "Unavailable"
              }
            />

            <InformationRow
              label="Model availability"
              value={
                health === null
                  ? "Unknown"
                  : health.model_available
                    ? "Available"
                    : "Unavailable"
              }
            />

            <InformationRow
              label="Processing architecture"
              value={AI_LABEL}
            />

          </>

        )}

        {lastChecked && (
          <p className="mt-4 text-xs
            text-slate-500">

            Last checked: {lastChecked}

          </p>
        )}

        <div className="mt-4 flex
          items-start gap-3 rounded-lg
          border border-indigo-500/20
          bg-indigo-500/5 p-3">

          <Info
            size={17}
            className="shrink-0
              text-indigo-400"
          />

          <p className="text-xs leading-5
            text-slate-400">

            AI configuration is managed
            through the backend environment
            settings. This page displays the
            current configuration without
            modifying server settings.

          </p>

        </div>

      </section>


      {/* Backend information */}

      <section className="mb-6 rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-4 flex
          items-center gap-3">

          <Server
            size={21}
            className="text-indigo-400"
          />

          <h2 className="font-semibold
            text-white">

            Application information

          </h2>

        </div>

        <InformationRow
          label="Application"
          value="Knowledge AI"
        />

        <InformationRow
          label="Backend API"
          value={API_URL}
        />

        <InformationRow
          label="Backend framework"
          value="FastAPI"
        />

        <InformationRow
          label="Frontend framework"
          value="Next.js"
        />

        <InformationRow
          label="Database architecture"
          value="PostgreSQL + pgvector"
        />

        <InformationRow
          label="Release stage"
          value="Local MVP"
        />

      </section>


      {/* Workspace security */}

      <section className="mb-6 rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-5 flex
          items-center gap-3">

          <ShieldCheck
            size={22}
            className="text-emerald-400"
          />

          <h2 className="font-semibold
            text-white">

            Workspace security

          </h2>

        </div>

        <div className="space-y-3">

          {securityFeatures.map((feature) => (
            <div
              key={feature.title}
              className="flex items-start
                gap-3 rounded-xl border
                border-slate-800 p-4"
            >

              <CheckCircle2
                size={19}
                className="mt-0.5 shrink-0
                  text-emerald-400"
              />

              <div>

                <p className="text-sm
                  font-medium text-slate-200">

                  {feature.title}

                </p>

                <p className="mt-1 text-xs
                  leading-5 text-slate-500">

                  {feature.description}

                </p>

              </div>

            </div>
          ))}

        </div>

        <p className="mt-4 text-xs
          leading-5 text-slate-500">

          These are implemented security
          controls, not live security audit
          results. Access permissions are
          enforced by the backend.

        </p>

      </section>


      {/* Session management */}

      <section className="rounded-2xl
        border border-slate-800
        bg-[#111827] p-5 md:p-6">

        <div className="mb-3 flex
          items-center gap-3">

          <LogOut
            size={21}
            className="text-red-400"
          />

          <h2 className="font-semibold
            text-white">

            Session management

          </h2>

        </div>

        <p className="mb-5 text-sm
          leading-6 text-slate-400">

          Sign out of your current workspace.
          Your saved documents and conversations
          will remain in the database.

        </p>

        <button
          type="button"
          onClick={handleLogout}
          className="flex items-center
            gap-2 rounded-lg border
            border-red-500/30
            bg-red-500/5 px-4 py-3
            text-sm font-medium
            text-red-400
            hover:bg-red-500/15"
        >

          <LogOut size={17} />

          Sign out

        </button>

      </section>


      {/* Footer */}

      <div className="mt-8 pb-4
        text-center text-xs text-slate-600">

        Knowledge AI · Enterprise Intelligence
        · Local MVP

      </div>

    </div>
  );
}
