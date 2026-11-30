"use client";

import AgentGraph from "./AgentGraph";
import AuditTimeline from "./AuditTimeline";
import { deriveAuditState } from "@/lib/audit-state";

import type { AuditEvent } from "@/types/api";

interface Props {
  events: AuditEvent[];
  busy: boolean;
  connection: string;
  auditId: string;
}

export default function AuditExecution({
  events,
  busy,
  connection,
  auditId,
}: Props) {
  const state = deriveAuditState(events);

  return (
    <section className="border-t border-white/10 py-10">

      <div className="mb-6 flex items-center gap-3 font-mono text-[11px] uppercase tracking-widest text-muted">
        <span className="bg-accent px-2 py-1 text-black">
          004
        </span>
        Agent orchestration
      </div>

      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <h2 className="text-4xl font-bold tracking-tighter md:text-5xl">
          Intelligence in motion
          <span className="text-accent">.</span>
        </h2>

        <span className="flex items-center gap-2 font-mono text-xs uppercase text-muted">
          <span
            className={`h-2 w-2 rounded-full ${
              busy
                ? "animate-pulse bg-accent"
                : "bg-neutral-500"
            }`}
          />
          {busy ? connection : "Execution ended"}
        </span>
      </div>

      <div className="grid gap-4 xl:grid-cols-[2fr_1fr]">
        <AgentGraph key={auditId} events={events} />
        <AuditTimeline events={events} />
      </div>

      {state.reason && (
        <div className="mt-4 border border-white/10 bg-surface p-6">
          <p className="mb-3 font-mono text-[10px] uppercase tracking-widest text-accent">
            Latest supervisor decision
          </p>

          <p className="text-sm leading-relaxed">
            {state.reason}
          </p>

          {state.task && (
            <div className="mt-4 border-t border-white/10 pt-4">
              <p className="mb-2 font-mono text-[10px] uppercase text-muted">
                Delegated objective
              </p>

              <p className="text-sm leading-relaxed text-muted">
                {state.task}
              </p>
            </div>
          )}
        </div>
      )}

    </section>
  );
}