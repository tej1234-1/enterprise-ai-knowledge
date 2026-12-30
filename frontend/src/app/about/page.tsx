import type { Metadata } from "next";
import Link from "next/link";
import { BrainCircuit, FileText, MessageSquare, Search, ShieldCheck, ArrowRight } from "lucide-react";

export const metadata: Metadata = {
  title: "Knowledge AI — Enterprise AI Knowledge Base & Document Intelligence",
  description: "Explore Knowledge AI, a document intelligence demo by Murari Tej. Upload public PDF or DOCX files, search by meaning, ask AI questions, and trace answers to their sources.",
  alternates: { canonical: "https://knowledge-ai-web.onrender.com/about/" },
  robots: { index: true, follow: true },
  openGraph: {
    title: "Knowledge AI — Enterprise AI Knowledge Base",
    description: "Search documents by meaning and ask questions with source citations.",
    url: "https://knowledge-ai-web.onrender.com/about/",
    type: "website",
  },
};

const features = [
  { icon: FileText, title: "Document management", text: "Upload PDF or DOCX demonstration documents and extract searchable text." },
  { icon: Search, title: "Semantic search", text: "Find relevant passages by meaning instead of exact keyword matches." },
  { icon: MessageSquare, title: "Document Q&A", text: "Ask questions with streaming AI answers and references to source passages." },
  { icon: ShieldCheck, title: "Separate workspaces", text: "Explore organization-based access and administrator and member roles." },
];

export default function AboutPage() {
  return (
    <main className="min-h-dvh bg-[#0b101a] text-slate-200">
      <header className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-6 py-6">
        <Link href="/about/" className="flex items-center gap-3 font-bold text-white">
          <span className="rounded-xl bg-indigo-600 p-2.5"><BrainCircuit size={24} /></span>
          Knowledge AI
        </Link>
        <Link href="/login/" className="rounded-lg border border-slate-700 px-4 py-2 text-sm hover:bg-slate-800">Sign in</Link>
      </header>
      <section className="mx-auto max-w-6xl px-6 pb-16 pt-12 sm:pt-20">
        <div className="max-w-3xl">
          <p className="text-sm font-semibold text-indigo-300">Enterprise AI knowledge base</p>
          <h1 className="mt-5 text-4xl font-bold leading-tight tracking-tight text-white sm:text-6xl">Find the answers inside your documents.</h1>
          <p className="mt-6 text-lg leading-8 text-slate-400">Knowledge AI is a document intelligence project by Murari Tej. It combines document processing, semantic search and retrieval-augmented generation (RAG) to help users explore their knowledge with source references.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/register/" className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 font-semibold text-white hover:bg-indigo-500">Create a demo workspace <ArrowRight size={18} /></Link>
            <Link href="/login/" className="rounded-xl border border-slate-700 px-5 py-3 font-semibold hover:bg-slate-800">Open Knowledge AI</Link>
          </div>
        </div>
        <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, text }) => (
            <article key={title} className="rounded-2xl border border-slate-800 bg-[#101725] p-5">
              <Icon size={26} className="text-indigo-400" />
              <h2 className="mt-4 font-semibold text-white">{title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">{text}</p>
            </article>
          ))}
        </div>
        <section className="mt-10 rounded-2xl border border-amber-500/30 bg-amber-500/10 p-5 text-sm leading-7 text-amber-100">
          <h2 className="font-semibold text-amber-200">Public demonstration</h2>
          <p className="mt-1">Use only public or synthetic demonstration documents. Do not upload confidential, sensitive or personal information. The cloud demo processes documents and questions with external AI providers (Gemini and Groq). Free-tier quotas and availability limits apply.</p>
        </section>
        <p className="mt-10 text-sm text-slate-400">Built with Next.js, FastAPI, PostgreSQL and pgvector. <a href="https://github.com/tej1234-1/enterprise-ai-knowledge" className="text-indigo-300 underline">View the source on GitHub.</a></p>
      </section>
    </main>
  );
}
