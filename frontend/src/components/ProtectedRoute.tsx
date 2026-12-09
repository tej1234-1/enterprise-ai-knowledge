
"use client";

import { useEffect, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import { LoaderCircle } from "lucide-react";

import { useAuth } from "@/context/AuthContext";

export default function ProtectedRoute({
  children,
}: {
  children: ReactNode;
}) {
  const router = useRouter();
  const { loading, isAuthenticated } = useAuth();

  useEffect(() => {
    if (!loading && !isAuthenticated) {
      router.replace("/login");
    }
  }, [loading, isAuthenticated, router]);

  if (loading || !isAuthenticated) {
    return (
      <div className="flex min-h-screen flex-col
      items-center justify-center gap-4 bg-[#0b101a]">

        <LoaderCircle
          size={36}
          className="animate-spin text-indigo-400"
        />

        <p className="text-sm text-slate-400">
          Verifying your session...
        </p>

      </div>
    );
  }

  return <>{children}</>;
}
