"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, AlertTriangle } from "lucide-react";

import Navbar from "@/components/landing/Navbar";
import IngestionLoader from "@/app/workspace/IngestionLoader";
import RepositoryOverview from "@/app/workspace/RepositoryOverview";

import { api } from "@/lib/api";
import type { Repository } from "@/types/api";
import AuditWorkspace from "@/components/workspace/AuditWorkspace"

// Prevent duplicate ingestion requests during React Strict Mode.
const pendingRequests = new Map<string, Promise<Repository>>();

function ingestOnce(url: string) {
  const existing = pendingRequests.get(url);

  if (existing) return existing;

  const request = api.ingestRepository(url).finally(() => {
    pendingRequests.delete(url);
  });

  pendingRequests.set(url, request);

  return request;
}

function WorkspaceContent() {
  const searchParams = useSearchParams();
  const url = searchParams.get("repo");

  const [repository, setRepository] =
    useState<Repository | null>(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!url) {
      setError("No repository URL provided.");
      setLoading(false);
      return;
    }

    let active = true;

    setLoading(true);
    setError("");
    setRepository(null);

    ingestOnce(url)
      .then((result) => {
        if (active) setRepository(result);
      })
      .catch((err) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [url]);

  return (
    <main className="mx-auto min-h-screen max-w-[1600px] px-6 md:px-12 lg:px-16">
      <Navbar />

      {loading && url && (
        <IngestionLoader url={url} />
      )}

      {error && (
        <div className="mx-auto mt-20 max-w-xl border border-white/15 bg-surface p-8">

          <AlertTriangle
            size={32}
            className="mb-6 text-red-400"
          />

          <h1 className="text-3xl font-bold tracking-tight">
            Something went wrong.
          </h1>

          <p className="mt-4 text-muted">
            {error}
          </p>

          <Link
            href="/"
            className="mt-8 inline-flex items-center gap-2 bg-accent px-5 py-3 font-bold text-black"
          >
            <ArrowLeft size={16} />
            Return home
          </Link>

        </div>
      )}

      {!loading && repository && (
          <>
            <RepositoryOverview repository={repository} />

            <AuditWorkspace
              key={repository.repository_id}
              repository={repository}
            />
          </>
        )}
    </main>
  );
}

export default function WorkspacePage() {
  return (
    <Suspense fallback={null}>
      <WorkspaceContent />
    </Suspense>
  );
}