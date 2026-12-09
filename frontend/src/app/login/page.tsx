
"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import {
  Eye,
  EyeOff,
  LoaderCircle,
  ArrowRight,
  AlertCircle,
  Mail,
  LockKeyhole,
} from "lucide-react";

import AuthLayout from "@/components/AuthLayout";
import { useAuth } from "@/context/AuthContext";

export default function LoginPage() {
  const router = useRouter();
  const { login, isAuthenticated, loading } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!loading && isAuthenticated) {
      router.replace("/");
    }
  }, [loading, isAuthenticated, router]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);

    try {
      await login({
        email: email.trim(),
        password,
      });

      router.replace("/");
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Unable to sign in"
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight text-white">
          Welcome back
        </h1>

        <p className="mt-3 text-sm text-slate-400">
          Sign in to your enterprise workspace.
        </p>
      </div>

      {error && (
        <div role="alert" className="mb-6 flex items-start gap-3
        rounded-xl border border-red-500/30 bg-red-500/10
        p-4 text-sm text-red-300">
          <AlertCircle size={18} className="shrink-0" />
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">

        <div>
          <label htmlFor="email"
            className="mb-2 block text-sm font-medium">
            Email address
          </label>

          <div className="flex items-center gap-3 rounded-xl
          border border-slate-700 bg-[#111827] px-4
          focus-within:border-indigo-500">

            <Mail size={18} className="text-slate-500" />

            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="you@company.com"
              className="w-full bg-transparent py-3.5
              text-sm outline-none"
            />
          </div>
        </div>

        <div>
          <label htmlFor="password"
            className="mb-2 block text-sm font-medium">
            Password
          </label>

          <div className="flex items-center gap-3 rounded-xl
          border border-slate-700 bg-[#111827] px-4
          focus-within:border-indigo-500">

            <LockKeyhole size={18} className="text-slate-500" />

            <input
              id="password"
              type={showPassword ? "text" : "password"}
              autoComplete="current-password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              className="w-full bg-transparent py-3.5
              text-sm outline-none"
            />

            <button
              type="button"
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() => setShowPassword(!showPassword)}
              className="text-slate-500 hover:text-white"
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={submitting || loading}
          className="flex w-full items-center justify-center
          gap-2 rounded-xl bg-indigo-600 py-3.5
          text-sm font-semibold text-white
          hover:bg-indigo-500"
        >
          {submitting ? (
            <>
              <LoaderCircle size={18} className="animate-spin" />
              Signing in...
            </>
          ) : (
            <>
              Sign in
              <ArrowRight size={18} />
            </>
          )}
        </button>

      </form>

      <p className="mt-8 text-center text-sm text-slate-400">
        New organization?{" "}
        <Link
          href="/register"
          className="font-semibold text-indigo-400
          hover:text-indigo-300"
        >
          Create an account
        </Link>
      </p>
    </AuthLayout>
  );
}
