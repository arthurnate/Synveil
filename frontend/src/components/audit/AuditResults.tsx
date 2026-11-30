"use client";

import { useState } from "react";
import {
  ShieldCheck,
  ScanSearch,
  Clock3,
  ShieldX,
} from "lucide-react";

import FindingCard from "./FindingCard";

import type {
  Audit,
  Repository,
  Severity,
  AgentName,
} from "@/types/api";

const severities: Severity[] = [
  "critical",
  "high",
  "medium",
  "low",
  "info",
];

export default function AuditResults({
  audit,
  repository,
}: {
  audit: Audit;
  repository: Repository;
}) {
  const [severity, setSeverity] =
    useState<Severity | "all">("all");

  const [category, setCategory] =
    useState<AgentName | "all">("all");

  const confirmed = audit.verified_findings.filter(
    (item) => item.decision.verdict === "confirmed"
  );

  const rejected = audit.verified_findings.filter(
    (item) => item.decision.verdict === "rejected"
  );

  const uncertain = audit.verified_findings.filter(
    (item) => item.decision.verdict === "uncertain"
  );

  const findings = confirmed
    .map((verification) => ({
      verification,
      finding:
        verification.decision.corrected_finding ??
        verification.original_finding,
    }))
    .filter(({ finding }) => {
      return (
        (severity === "all" || finding.severity === severity) &&
        (category === "all" || finding.category === category)
      );
    })
    .sort(
      (a, b) =>
        severities.indexOf(a.finding.severity) -
        severities.indexOf(b.finding.severity)
    );

  const metrics = [
    {
      label: "Raw findings",
      value: audit.findings.length,
      icon: ScanSearch,
    },
    {
      label: "Confirmed",
      value: audit.final_findings.length,
      icon: ShieldCheck,
    },
    {
      label: "Rejected",
      value: rejected.length,
      icon: ShieldX,
    },
    {
      label: "Execution time",
      value: `${audit.execution_time?.toFixed(1) ?? "—"}s`,
      icon: Clock3,
    },
  ];

  return (
    <section className="border-t border-white/10 py-10">

      <div className="mb-6 flex items-center gap-3 font-mono text-[11px] uppercase tracking-widest text-muted">
        <span className="bg-accent px-2 py-1 text-black">
          005
        </span>
        Audit intelligence
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4">
        <h2 className="text-4xl font-bold tracking-tighter md:text-5xl">
          Beyond the surface
          <span className="text-accent">.</span>
        </h2>

        <span className={`border px-3 py-2 font-mono text-[10px] uppercase tracking-widest ${
          audit.status === "completed"
            ? "border-accent/30 text-accent"
            : "border-amber-400/30 text-amber-400"
        }`}>
          {audit.status}
        </span>
      </div>

      {audit.status === "partial" && (
        <p className="mt-5 border-l-2 border-amber-400 pl-4 text-sm text-muted">
          Some analysis tasks did not complete successfully.
          Available verified findings are displayed below.
        </p>
      )}

      <div className="mt-8 grid gap-px border border-white/10 bg-white/10 sm:grid-cols-2 lg:grid-cols-4">
        {metrics.map((metric, index) => (
          <div
            key={metric.label}
            className={`p-6 ${
              index === 1
                ? "bg-accent text-black"
                : "bg-surface"
            }`}
          >
            <metric.icon size={22} strokeWidth={1.5} />

            <p className="mt-6 text-4xl font-bold tracking-tighter">
              {metric.value}
            </p>

            <p className="mt-2 font-mono text-[10px] uppercase tracking-wider opacity-60">
              {metric.label}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-10 flex flex-wrap items-center justify-between gap-4">

        <div className="flex flex-wrap gap-2">
          {(["all", ...severities] as const).map((level) => (
            <button
              key={level}
              type="button"
              aria-pressed={severity === level}
              onClick={() => setSeverity(level)}
              className={`cursor-pointer border px-3 py-2 font-mono text-[10px] uppercase transition-colors ${
                severity === level
                  ? "border-accent bg-accent text-black"
                  : "border-white/15 text-muted hover:text-white"
              }`}
            >
              {level}
            </button>
          ))}
        </div>

        <select
          aria-label="Finding category"
          value={category}
          onChange={(e) =>
            setCategory(e.target.value as AgentName | "all")
          }
          className="border border-white/15 bg-surface px-4 py-2 text-xs outline-none focus:border-accent"
        >
          <option value="all">All categories</option>
          <option value="security">Security</option>
          <option value="architecture">Architecture</option>
          <option value="code_quality">Code quality</option>
        </select>
      </div>

      <p className="my-5 font-mono text-[10px] uppercase tracking-widest text-muted">
        Showing {findings.length} of {confirmed.length} confirmed findings
      </p>

      <div className="space-y-4">
        {findings.map(({ finding, verification }, index) => (
          <FindingCard
            key={`${finding.file_path}-${finding.line_number}-${finding.title}-${index}`}
            finding={finding}
            verification={verification}
            repositoryUrl={repository.url}
            commitHash={repository.commit_hash}
          />
        ))}

        {!findings.length && (
          <div className="border border-white/10 bg-surface p-10 text-center">
            <ScanSearch
              size={32}
              className="mx-auto mb-4 text-muted"
            />
            <p className="text-sm text-muted">
              No confirmed findings match these filters.
            </p>
          </div>
        )}
      </div>

      <p className="mt-6 font-mono text-[10px] uppercase tracking-widest text-muted">
        {rejected.length} rejected / {uncertain.length} uncertain
        findings excluded from confirmed results
      </p>

      <p className="mt-3 text-xs leading-relaxed text-muted">
        AI-generated findings require human review.
        Verification does not guarantee correctness or complete
        repository coverage.
      </p>
    </section>
  );
}