
import type { ReactNode } from "react";

import {
  BrainCircuit,
  ShieldCheck,
  Cpu,
  FileCheck,
  Building2,
} from "lucide-react";

const features = [
  {
    icon: ShieldCheck,
    title: "Secure by design",
    description: "Isolated organization workspaces",
  },
  {
    icon: Cpu,
    title: "Private local AI",
    description: "No external AI API required",
  },
  {
    icon: FileCheck,
    title: "Source citations",
    description: "Answers grounded in your documents",
  },
  {
    icon: Building2,
    title: "Enterprise ready architecture",
    description: "Role-based access and multi-tenancy",
  },
];

export default function AuthLayout({
  children,
}: {
  children: ReactNode;
}) {
  return (
    <main className="min-h-screen bg-[#0b101a] text-slate-200
    lg:grid lg:grid-cols-2">

      <section className="relative hidden flex-col justify-between
      overflow-hidden border-r border-slate-800
      bg-[#111827] p-12 lg:flex xl:p-16">

        <div className="pointer-events-none absolute -left-40
        -top-40 h-96 w-96 rounded-full bg-indigo-600/20
        blur-[120px]" />

        <div className="relative flex items-center gap-3">
          <div className="rounded-xl bg-indigo-600 p-3">
            <BrainCircuit size={28} />
          </div>

          <div>
            <h1 className="text-xl font-bold text-white">
              Knowledge AI
            </h1>

            <p className="text-xs text-slate-400">
              Enterprise Intelligence
            </p>
          </div>
        </div>

        <div className="relative my-12 max-w-xl">
          <div className="mb-6 inline-flex rounded-full
          border border-indigo-500/30 bg-indigo-500/10
          px-4 py-2 text-xs text-indigo-300">
            AI-powered document intelligence
          </div>

          <h2 className="text-4xl font-bold leading-tight
          tracking-tight text-white xl:text-5xl">
            Intelligence starts with your knowledge.
          </h2>

          <p className="mt-6 text-base leading-7 text-slate-400">
            Transform enterprise documents into actionable
            insights with private AI and reliable source
            references.
          </p>

          <div className="mt-10 space-y-6">
            {features.map((feature) => (
              <div
                key={feature.title}
                className="flex items-center gap-4"
              >
                <div className="rounded-xl border
                border-indigo-500/20 bg-indigo-500/10 p-3">
                  <feature.icon
                    size={22}
                    className="text-indigo-400"
                  />
                </div>

                <div>
                  <p className="text-sm font-semibold">
                    {feature.title}
                  </p>

                  <p className="mt-1 text-xs text-slate-400">
                    {feature.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <p className="relative text-xs text-slate-500">
          Knowledge AI · Enterprise Document Intelligence
        </p>
      </section>

      <section className="flex min-h-screen items-center
      justify-center px-6 py-12">

        <div className="w-full max-w-md">
          <div className="mb-10 flex items-center gap-3 lg:hidden">
            <div className="rounded-xl bg-indigo-600 p-3">
              <BrainCircuit size={24} />
            </div>

            <span className="text-xl font-bold">
              Knowledge AI
            </span>
          </div>

          {children}
        </div>

      </section>
    </main>
  );
}
