"use client";

import { useState } from "react";
import {
  ChevronDown,
  ArrowUpRight,
  ShieldCheck,
  FileCode,
} from "lucide-react";

import type {
  AuditFinding,
  VerifiedFinding,
} from "@/types/api";

const severityColors = {
  critical: "text-red-500",
  high: "text-red-400",
  medium: "text-amber-400",
  low: "text-sky-400",
  info: "text-muted",
};

interface Props {
  finding: AuditFinding;
  verification?: VerifiedFinding;
  repositoryUrl: string;
  commitHash: string;
}

export default function FindingCard({
  finding,
  verification,
  repositoryUrl,
  commitHash,
}: Props) {
  const [expanded, setExpanded] = useState(false);

  const evidence = verification?.evidence;
  const decision = verification?.decision;

  const filePath = finding.file_path
    .split("/")
    .map(encodeURIComponent)
    .join("/");

  const sourceUrl =
    `${repositoryUrl.replace(/\/$/, "").replace(/\.git$/, "")}` +
    `/blob/${commitHash}/${filePath}` +
    (finding.line_number ? `#L${finding.line_number}` : "");

  return (
    <article className="border border-white/10 bg-surface transition-colors hover:border-white/25">
      <div className="p-6">

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-4 font-mono text-[10px] uppercase tracking-widest">
            <span className={severityColors[finding.severity]}>
              {finding.severity}
            </span>

            <span className="text-muted">
              {finding.category.replaceAll("_", " ")}
            </span>
          </div>

          {decision && (
            <span className="flex items-center gap-2 font-mono text-[10px] uppercase text-accent">
              <ShieldCheck size={14} />
              {decision.verdict}
            </span>
          )}
        </div>

        <h3 className="mt-5 text-xl font-bold tracking-tight">
          {finding.title}
        </h3>

        <a
          href={sourceUrl}
          target="_blank"
          rel="noopener noreferrer"
          className="mt-3 inline-flex max-w-full items-center gap-2 break-all font-mono text-xs text-muted hover:text-accent"
        >
          <FileCode size={14} className="shrink-0" />
          {finding.file_path}
          {finding.line_number
            ? `:${finding.line_number}`
            : ""}
          <ArrowUpRight size={12} className="shrink-0" />
        </a>

        <p className="mt-5 text-sm leading-relaxed text-muted">
          {finding.description}
        </p>

        <div className="mt-5 border-l-2 border-accent/50 pl-4">
          <p className="mb-2 font-mono text-[10px] uppercase tracking-widest text-accent">
            Recommendation
          </p>

          <p className="text-sm leading-relaxed">
            {finding.recommendation}
          </p>
        </div>

        {verification && (
          <button
            type="button"
            aria-expanded={expanded}
            onClick={() => setExpanded(!expanded)}
            className="mt-6 flex cursor-pointer items-center gap-3 border border-white/15 px-4 py-2.5 text-xs transition-colors hover:border-accent hover:text-accent"
          >
            {expanded ? "Hide evidence" : "Inspect evidence"}

            <ChevronDown
              size={14}
              className={`transition-transform ${
                expanded ? "rotate-180" : ""
              }`}
            />
          </button>
        )}
      </div>

      {expanded && verification && (
        <div className="space-y-6 border-t border-white/10 bg-[#0c0c0c] p-6">

          <div>
            <p className="mb-3 font-mono text-[10px] uppercase tracking-widest text-muted">
              Original source evidence
            </p>

            {evidence?.source_excerpt ? (
              <pre className="max-h-80 overflow-auto border border-white/10 bg-black p-4 font-mono text-xs leading-relaxed text-neutral-300">
                <code>{evidence.source_excerpt}</code>
              </pre>
            ) : (
              <p className="text-sm text-muted">
                No source excerpt available.
              </p>
            )}
          </div>

          <div>
            <p className="mb-3 font-mono text-[10px] uppercase tracking-widest text-accent">
              Verification rationale
            </p>

            <p className="text-sm leading-relaxed text-muted">
              {decision?.reason}
            </p>

            <div className="mt-4 flex flex-wrap gap-5 font-mono text-[10px] uppercase text-muted">
              <span>Confidence: {decision?.confidence}</span>
              <span>
                Attempts: {verification.verification_attempts}
              </span>
              <span>
                Evidence: {evidence?.valid ? "Valid" : "Invalid"}
              </span>
            </div>
          </div>

          {decision?.corrected_finding && (
            <div className="border border-accent/20 bg-accent/5 p-4">
              <p className="font-mono text-[10px] uppercase text-accent">
                Refined by verification agent
              </p>

              <p className="mt-2 text-sm text-muted">
                The original finding was revised during
                verification.
              </p>
            </div>
          )}
        </div>
      )}
    </article>
  );
}