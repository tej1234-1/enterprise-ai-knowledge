
"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import {
  Eye,
  EyeOff,
  LoaderCircle,
  AlertCircle,
  ArrowRight,
  CheckCircle2,
} from "lucide-react";

import AuthLayout from "@/components/AuthLayout";
import { useAuth } from "@/context/AuthContext";

const inputClass =
  "w-full rounded-xl border border-slate-700 " +
  "bg-[#111827] px-4 py-3 text-sm outline-none " +
  "focus:border-indigo-500";

function generateSlug(name: string) {
  return name
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export default function RegisterPage() {
  const router = useRouter();
  const { register } = useAuth();

  const [organizationName, setOrganizationName] = useState("");
  const [organizationSlug, setOrganizationSlug] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [showPassword, setShowPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    if (password.length < 8) {
      setError("Password must contain at least 8 characters.");
      return;
    }

    setSubmitting(true);

    try {
      await register({
        organization_name: organizationName.trim(),
        organization_slug: organizationSlug.trim(),
        name: name.trim(),
        email: email.trim(),
        password,
      });

      setSuccess(true);
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Registration failed"
      );
    } finally {
      setSubmitting(false);
    }
  }

  if (success) {
    return (
      <AuthLayout>
        <div className="text-center">
          <CheckCircle2
            size={64}
            className="mx-auto mb-6 text-emerald-400"
          />

          <h1 className="text-3xl font-bold text-white">
            Workspace created
          </h1>

          <p className="mt-4 text-sm leading-6 text-slate-400">
            Your organization and administrator account
            have been successfully registered.
          </p>

          <button
            onClick={() => router.replace("/login")}
            className="mt-8 w-full rounded-xl bg-indigo-600
            py-3.5 text-sm font-semibold hover:bg-indigo-500"
          >
            Continue to sign in
          </button>
        </div>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout>
      <div className="mb-7">
        <h1 className="text-3xl font-bold tracking-tight text-white">
          Create your workspace
        </h1>

        <p className="mt-3 text-sm text-slate-400">
          Register your organization to get started.
        </p>
      </div>

      {error && (
        <div role="alert" className="mb-5 flex items-start gap-3
        rounded-xl border border-red-500/30 bg-red-500/10
        p-4 text-sm text-red-300">
          <AlertCircle size={18} className="shrink-0" />
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">

        <div>
          <label htmlFor="organizationName"
            className="mb-2 block text-sm font-medium">
            Organization name
          </label>

          <input
            id="organizationName"
            className={inputClass}
            value={organizationName}
            onChange={(event) => {
              setOrganizationName(event.target.value);
              setOrganizationSlug(generateSlug(event.target.value));
            }}
            placeholder="Acme Technologies"
            required
            maxLength={150}
          />
        </div>

        <div>
          <label htmlFor="organizationSlug"
            className="mb-2 block text-sm font-medium">
            Organization slug
          </label>

          <input
            id="organizationSlug"
            className={inputClass}
            value={organizationSlug}
            onChange={(event) =>
              setOrganizationSlug(event.target.value)
            }
            placeholder="acme-technologies"
            pattern="[a-z0-9]+(-[a-z0-9]+)*"
            required
          />

          <p className="mt-1.5 text-xs text-slate-500">
            Unique identifier for your workspace.
          </p>
        </div>

        <div>
          <label htmlFor="name"
            className="mb-2 block text-sm font-medium">
            Full name
          </label>

          <input
            id="name"
            className={inputClass}
            value={name}
            onChange={(event) => setName(event.target.value)}
            autoComplete="name"
            placeholder="Your full name"
            required
            maxLength={100}
          />
        </div>

        <div>
          <label htmlFor="email"
            className="mb-2 block text-sm font-medium">
            Work email
          </label>

          <input
            id="email"
            type="email"
            autoComplete="email"
            className={inputClass}
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@company.com"
            required
          />
        </div>

        <div>
          <label htmlFor="password"
            className="mb-2 block text-sm font-medium">
            Password
          </label>

          <div className="relative">
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              autoComplete="new-password"
              className={`${inputClass} pr-12`}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Minimum 8 characters"
              minLength={8}
              maxLength={128}
              required
            />

            <button
              type="button"
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-4 top-3.5 text-slate-500"
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>
        </div>

        <div>
          <label htmlFor="confirmPassword"
            className="mb-2 block text-sm font-medium">
            Confirm password
          </label>

          <input
            id="confirmPassword"
            type={showPassword ? "text" : "password"}
            autoComplete="new-password"
            className={inputClass}
            value={confirmPassword}
            onChange={(event) =>
              setConfirmPassword(event.target.value)
            }
            placeholder="Repeat your password"
            required
          />
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="flex w-full items-center justify-center
          gap-2 rounded-xl bg-indigo-600 py-3.5
          text-sm font-semibold hover:bg-indigo-500"
        >
          {submitting ? (
            <>
              <LoaderCircle size={18} className="animate-spin" />
              Creating workspace...
            </>
          ) : (
            <>
              Create workspace
              <ArrowRight size={18} />
            </>
          )}
        </button>

      </form>

      <p className="mt-6 text-center text-sm text-slate-400">
        Already have an account?{" "}
        <Link
          href="/login"
          className="font-semibold text-indigo-400"
        >
          Sign in
        </Link>
      </p>
    </AuthLayout>
  );
}
