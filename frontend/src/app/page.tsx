
"use client";

import { useState } from "react";

import {
  BrainCircuit,
  LayoutDashboard,
  Files,
  MessageSquare,
  Search,
  Settings,
  ShieldCheck,
  CircleUser,
  LogOut,
  Menu,
  X,
} from "lucide-react";

import ProtectedRoute from "@/components/ProtectedRoute";
import { useAuth } from "@/context/AuthContext";

import DocumentManager from
  "@/components/documents/DocumentManager";

import ChatInterface from
  "@/components/chat/ChatInterface";

import OverviewDashboard from
  "@/components/overview/OverviewDashboard";

import SemanticSearch from
  "@/components/search/SemanticSearch";

import SettingsPage from
  "@/components/settings/SettingsPage";


const navigation = [
  {
    name: "Overview",
    icon: LayoutDashboard,
  },
  {
    name: "Documents",
    icon: Files,
  },
  {
    name: "AI Assistant",
    icon: MessageSquare,
  },
  {
    name: "Search",
    icon: Search,
  },
];


function Dashboard() {
  const { user, logout } = useAuth();

  const [activePage, setActivePage] =
    useState("Overview");

  const [sidebarOpen, setSidebarOpen] =
    useState(false);


  function navigate(page: string) {
    setActivePage(page);
    setSidebarOpen(false);
  }


  return (
    <div className="flex h-dvh overflow-hidden
      bg-[#0b101a] text-slate-200">

      {/* Mobile navigation overlay */}

      {sidebarOpen && (
        <button
          type="button"
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-30
            bg-black/60 md:hidden"
        />
      )}


      {/* Main sidebar */}

      <aside className={`fixed inset-y-0 left-0
        z-40 flex w-56 shrink-0 flex-col
        border-r border-slate-800 bg-[#101725]
        transition-transform md:relative
        md:translate-x-0
        ${
          sidebarOpen
            ? "translate-x-0"
            : "-translate-x-full"
        }`}>

        {/* Application branding */}

        <div className="flex items-center gap-3
          border-b border-slate-800 p-5">

          <div className="rounded-xl
            bg-indigo-600 p-2.5">

            <BrainCircuit size={24} />

          </div>

          <div className="min-w-0 flex-1">

            <p className="font-bold text-white">
              Knowledge AI
            </p>

            <p className="mt-1 text-[10px]
              text-slate-500">
              Enterprise Intelligence
            </p>

          </div>

          <button
            type="button"
            aria-label="Close sidebar"
            onClick={() => setSidebarOpen(false)}
            className="md:hidden"
          >

            <X size={18} />

          </button>

        </div>


        {/* Workspace navigation */}

        <div className="flex-1 overflow-y-auto p-3">

          <p className="mb-3 mt-4 px-3
            text-[10px] font-semibold uppercase
            tracking-wider text-slate-500">

            Workspace

          </p>

          <nav className="space-y-1">

            {navigation.map((item) => (
              <button
                type="button"
                key={item.name}
                onClick={() => navigate(item.name)}
                aria-current={
                  activePage === item.name
                    ? "page"
                    : undefined
                }
                className={`flex w-full
                  items-center gap-3 rounded-xl
                  px-3 py-3 text-left text-sm
                  ${
                    activePage === item.name
                      ? "bg-indigo-500/15 text-indigo-300"
                      : "text-slate-400 hover:bg-slate-800"
                  }`}
              >

                <item.icon size={19} />

                {item.name}

              </button>
            ))}

          </nav>

        </div>


        {/* Settings and user account */}

        <div className="border-t
          border-slate-800 p-3">

          <button
            type="button"
            onClick={() => navigate("Settings")}
            aria-current={
              activePage === "Settings"
                ? "page"
                : undefined
            }
            className={`flex w-full items-center
              gap-3 rounded-lg p-3 text-sm
              ${
                activePage === "Settings"
                  ? "bg-indigo-500/15 text-indigo-300"
                  : "text-slate-400 hover:bg-slate-800"
              }`}
          >

            <Settings size={19} />

            Settings

          </button>

          <button
            type="button"
            onClick={logout}
            className="flex w-full items-center
              gap-3 rounded-lg p-3 text-sm
              text-slate-400 hover:bg-red-500/10
              hover:text-red-400"
          >

            <LogOut size={19} />

            Sign out

          </button>

          <div className="mt-3 flex items-center
            gap-3 rounded-xl bg-slate-800/50 p-3">

            <CircleUser
              size={28}
              className="shrink-0 text-indigo-400"
            />

            <div className="min-w-0">

              <p className="truncate text-sm
                font-medium text-white">

                {user?.name}

              </p>

              <p className="mt-1 text-[10px]
                capitalize text-slate-500">

                {user?.role} · Organization{" "}
                {user?.organization_id}

              </p>

            </div>

          </div>

        </div>

      </aside>


      {/* Main application area */}

      <main className="flex min-h-0 min-w-0
        flex-1 flex-col">

        {/* Application header */}

        <header className="flex shrink-0
          items-center gap-3 border-b
          border-slate-800 px-4 py-3">

          <button
            type="button"
            aria-label="Open navigation"
            onClick={() => setSidebarOpen(true)}
            className="rounded-lg p-2
              hover:bg-slate-800 md:hidden"
          >

            <Menu size={21} />

          </button>

          <h2 className="flex-1 text-sm
            font-semibold text-white">

            {activePage}

          </h2>

          <div className="flex items-center
            gap-2 rounded-full border
            border-slate-800 px-3 py-1.5
            text-xs text-slate-400">

            <ShieldCheck
              size={14}
              className="text-emerald-400"
            />

            Private workspace

          </div>

        </header>


        {/* Active page content */}

        <div className="min-h-0 flex-1
          overflow-hidden">

          {activePage === "Overview" ? (

            <div className="h-full overflow-y-auto">

              <OverviewDashboard
                onNavigate={navigate}
              />

            </div>

          ) : activePage === "Documents" ? (

            <div className="h-full overflow-y-auto">

              <DocumentManager />

            </div>

          ) : activePage === "AI Assistant" ? (

            <ChatInterface />

          ) : activePage === "Search" ? (

            <div className="h-full overflow-y-auto">

              <SemanticSearch />

            </div>

          ) : activePage === "Settings" ? (

            <div className="h-full overflow-y-auto">

              <SettingsPage />

            </div>

          ) : (

            <div className="flex h-full flex-col
              items-center justify-center
              gap-4 p-8 text-center">

              <LayoutDashboard
                size={48}
                className="text-indigo-400"
              />

              <h1 className="text-2xl
                font-bold text-white">

                Page not found

              </h1>

              <p className="max-w-md text-sm
                text-slate-400">

                The requested workspace section
                is unavailable.

              </p>

              <button
                type="button"
                onClick={() => navigate("Overview")}
                className="rounded-lg bg-indigo-600
                  px-4 py-2.5 text-sm font-medium
                  text-white hover:bg-indigo-500"
              >

                Return to overview

              </button>

            </div>

          )}

        </div>

      </main>

    </div>
  );
}


export default function Home() {
  return (
    <ProtectedRoute>
      <Dashboard />
    </ProtectedRoute>
  );
}
