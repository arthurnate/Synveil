"use client";

import { useEffect, useRef } from "react";

import type { AuditEvent } from "@/types/api";

function describeEvent(event: AuditEvent) {
  const data = event.data;

  switch (event.type) {
    case "audit_started":
      return "Repository audit initialized";

    case "supervisor_decision":
      return data.next_agent === "finish"
        ? "Routing complete — proceeding to verification"
        : `Supervisor delegated to ${String(
            data.next_agent
          ).replaceAll("_", " ")}`;

    case "agent_completed":
      return `${String(data.agent).replaceAll("_", " ")} finished — ${data.findings_count} findings`;

    case "verification_completed":
      return `Verification finished — ${data.confirmed} confirmed, ${data.rejected} rejected`;

    case "audit_completed":
      return `Audit finished — ${data.status}`;

    case "audit_failed":
      return "Audit execution failed";
  }
}

export default function AuditTimeline({
  events,
}: {
  events: AuditEvent[];
}) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;

    if (container) {
      container.scrollTop = container.scrollHeight;
    }
  }, [events.length]);

  return (
    <div
      ref={containerRef}
      className="h-[480px] overflow-y-auto border border-white/10 bg-surface p-5"
    >
      <p className="mb-6 font-mono text-[10px] uppercase tracking-widest text-muted">
        Execution timeline / {events.length} events
      </p>

      {!events.length && (
        <p className="text-sm text-muted">
          Awaiting execution events...
        </p>
      )}

      {events.map((event) => (
        <div
          key={event.id}
          className="relative ml-1 border-l border-white/15 pb-6 pl-5 last:pb-0"
        >
          <span
            className={`absolute -left-[4px] top-1.5 h-[7px] w-[7px] rounded-full ${
              event.type === "audit_failed"
                ? "bg-red-400"
                : "bg-accent"
            }`}
          />

          <p className="font-mono text-[10px] text-muted">
            {new Date(event.timestamp).toLocaleTimeString(
              "en-GB"
            )}
          </p>

          <p className="mt-2 text-sm font-medium capitalize">
            {describeEvent(event)}
          </p>

          {event.type === "supervisor_decision" && (
            <p className="mt-2 text-xs leading-relaxed text-muted">
              {String(event.data.reason ?? "")}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}