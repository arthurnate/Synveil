"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type {
  Audit,
  AuditMode,
  AuditEvent,
  AuditEventType,
} from "@/types/api";

const eventTypes: AuditEventType[] = [
  "audit_started",
  "supervisor_decision",
  "agent_completed",
  "verification_completed",
  "audit_completed",
  "audit_failed",
];

export function useAudit(repositoryId: string) {
  const [audit, setAudit] = useState<Audit | null>(null);
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [connection, setConnection] = useState("idle");

  const streamRef = useRef<EventSource | null>(null);
  const runningRef = useRef(false);
  const generationRef = useRef(0);

  useEffect(() => {
    return () => {
      generationRef.current++;
      streamRef.current?.close();
      runningRef.current = false;
    };
  }, []);

  async function startAudit(
    objective: string,
    auditMode: AuditMode = "custom"
  ) {
    if (runningRef.current) return;

    runningRef.current = true;
    const generation = ++generationRef.current;

    const isCurrent = () =>
      generation === generationRef.current;

    streamRef.current?.close();

    setBusy(true);
    setError("");
    setEvents([]);
    setAudit(null);
    setConnection("connecting");

    try {
      const result = await api.startAudit(
        repositoryId,
        objective,
        auditMode
      );

      if (!isCurrent()) return;

      setAudit(result);

      const stream = new EventSource(
        api.getAuditEventsUrl(result.audit_id)
      );

      streamRef.current = stream;

      const seen = new Set<number>();
      let finished = false;

      stream.onopen = () => {
        if (isCurrent()) setConnection("connected");
      };

      async function finishAudit() {
        if (finished || !isCurrent()) return;

        finished = true;
        stream.close();

        try {
          const finalAudit = await api.getAudit(result.audit_id);

          if (!isCurrent()) return;

          setAudit(finalAudit);

          if (finalAudit.status === "error") {
            setError(finalAudit.error || "Audit failed.");
          }
        } catch {
          if (isCurrent()) {
            setError("Unable to retrieve final audit results.");
          }
        } finally {
          if (isCurrent()) {
            setConnection("closed");
            setBusy(false);
            runningRef.current = false;
          }
        }
      }

      for (const type of eventTypes) {
        stream.addEventListener(type, (message) => {
          if (!isCurrent() || finished) return;

          const event: AuditEvent = JSON.parse(message.data);

          if (seen.has(event.id)) return;

          seen.add(event.id);
          setEvents((previous) => [...previous, event]);

          if (
            type === "audit_completed" ||
            type === "audit_failed"
          ) {
            void finishAudit();
          }
        });
      }

      stream.onerror = () => {
        if (!finished && isCurrent()) {
          setConnection("reconnecting");
        }
      };

    } catch (err) {
      if (!isCurrent()) return;

      setError(
        err instanceof Error
          ? err.message
          : "Unable to start audit."
      );

      setBusy(false);
      setConnection("closed");
      runningRef.current = false;
    }
  }

  return {
    audit,
    events,
    busy,
    error,
    connection,
    startAudit,
  };
}