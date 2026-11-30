"use client";

import AuditConfig from "@/components/audit/AuditConfig";
import AuditExecution from "@/components/audit/AuditExecution";
import { useAudit } from "@/hooks/useAudit";
import { useEffect, useRef } from "react";
import AuditResults from "@/components/audit/AuditResults";
import type { Repository } from "@/types/api";

export default function AuditWorkspace({
  repository,
}: {
  repository: Repository;
}) {
  const {
    audit,
    events,
    busy,
    error,
    connection,
    startAudit,
  } = useAudit(repository.repository_id)

  const executionRef = useRef<HTMLDivElement>(null);
  const resultsRef = useRef<HTMLDivElement>(null);

  const auditFinished =
    !busy &&
    audit !== null &&
    ["completed", "partial"].includes(audit.status);

  useEffect(() => {
    if (!busy) return;

    const frame = requestAnimationFrame(() => {
      executionRef.current?.scrollIntoView({
        behavior: window.matchMedia(
          "(prefers-reduced-motion: reduce)"
        ).matches
          ? "instant"
          : "smooth",
        block: "start",
      });
    });

    return () => cancelAnimationFrame(frame);
  }, [busy]);

  useEffect(() => {
  if (!auditFinished) return;

    const frame = requestAnimationFrame(() => {
      resultsRef.current?.scrollIntoView({
        behavior: window.matchMedia(
          "(prefers-reduced-motion: reduce)"
        ).matches
          ? "instant"
          : "smooth",
        block: "start",
      });
    });

    return () => cancelAnimationFrame(frame);
  }, [auditFinished, audit?.audit_id]);

  return (
    <>
      <AuditConfig onStart={startAudit} busy={busy} />

      {error && (
        <p className="my-4 border border-red-400/30 p-4 text-sm text-red-400">
          {error}
        </p>
      )}

      {(busy || audit) && (
      <div ref={executionRef} className="scroll-mt-6">
        <AuditExecution
          auditId={audit?.audit_id ?? "initializing"}
          events={events}
          busy={busy}
          connection={connection}
        />
      </div>
    )}

      {audit && auditFinished && (
        <div ref={resultsRef} className="scroll-mt-6">
          <AuditResults
            key={audit.audit_id}
            audit={audit}
            repository={repository}
          />
        </div>
      )}
    </>
  );
}