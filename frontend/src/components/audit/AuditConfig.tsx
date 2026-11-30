"use client";

import { useState } from "react";
import {
  Scan,
  ShieldCheck,
  Network,
  CodeXml,
  ArrowUpRight,
  CheckCircle2,
  LoaderCircle,
} from "lucide-react";
import type { AuditMode } from "@/types/api";

const presets = [
  {
    id: "comprehensive",
    title: "Comprehensive",
    description: "Full repository audit",
    icon: Scan,
    objective:
      "Perform a comprehensive audit of the repository covering architecture, security and code quality.",
  },
  {
    id: "security",
    title: "Security",
    description: "Vulnerabilities & risks",
    icon: ShieldCheck,
    objective:
      "Analyze the repository for security vulnerabilities, unsafe practices and potential security risks.",
  },
  {
    id: "architecture",
    title: "Architecture",
    description: "Structure & design patterns",
    icon: Network,
    objective:
      "Analyze the repository architecture, design patterns, modularity and structural weaknesses.",
  },
  {
    id: "code_quality",
    title: "Code quality",
    description: "Maintainability & reliability",
    icon: CodeXml,
    objective:
      "Analyze code quality, maintainability, reliability and potential implementation issues.",
  },
] as const;

interface AuditConfigProps {
  onStart: (
    objective: string,
    auditMode: AuditMode
  ) => Promise<void>;
  busy: boolean;
}

export default function AuditConfig({
  onStart,
  busy,
}: AuditConfigProps) {
  const [selected, setSelected] =
    useState<AuditMode>("comprehensive");

  const [objective, setObjective] =
    useState<string>(presets[0].objective);

  return (
    <section className="border-t border-white/10 py-10">

      <div className="mb-6 flex items-center gap-3 font-mono text-[11px] uppercase tracking-widest text-muted">
        <span className="bg-accent px-2 py-1 text-black">
          003
        </span>
        Audit configuration
      </div>

      <h2 className="text-4xl font-bold tracking-tighter md:text-5xl">
        Define your mission<span className="text-accent">.</span>
      </h2>

      <p className="mt-4 text-muted">
        Select an analysis scope or give the agents a custom objective.
      </p>

      <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {presets.map((preset) => {
          const active = selected === preset.id;

          return (
            <button
              key={preset.id}
              type="button"
              disabled={busy}
              aria-pressed={active}
              onClick={() => {
                setSelected(preset.id);
                setObjective(preset.objective);
              }}
              className={`group cursor-pointer border p-6 text-left transition-all duration-300 disabled:cursor-not-allowed ${
                active
                  ? "border-accent bg-accent/5"
                  : "border-white/10 bg-surface hover:border-white/40"
              }`}
            >
              <div className="flex items-center justify-between">
                <preset.icon
                  size={26}
                  strokeWidth={1.5}
                  className={active ? "text-accent" : "text-muted"}
                />

                {active && (
                  <CheckCircle2
                    size={16}
                    className="text-accent"
                  />
                )}
              </div>

              <h3 className="mt-8 text-lg font-bold">
                {preset.title}
              </h3>

              <p className="mt-2 text-sm text-muted">
                {preset.description}
              </p>
            </button>
          );
        })}
      </div>

      <div className="mt-8">
        <div className="mb-3 flex justify-between font-mono text-[10px] uppercase tracking-widest text-muted">
          <label htmlFor="audit-objective">
            Audit objective / Editable
          </label>

          <span>{objective.length}/2000</span>
        </div>

        <textarea
          id="audit-objective"
          value={objective}
          disabled={busy}
          maxLength={2000}
          onChange={(e) => {
            setObjective(e.target.value);
            setSelected("custom");
          }}
          rows={4}
          className="w-full resize-y border border-white/15 bg-surface p-5 text-sm leading-relaxed outline-none transition-colors focus:border-accent"
        />
      </div>

      <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
        <span className="flex items-center gap-2 font-mono text-[10px] uppercase tracking-wider text-muted">
          <span className="h-2 w-2 bg-accent" />
          {selected === "custom" ||
            selected === "comprehensive"
              ? "Autonomous agent routing enabled"
              : "Focused specialist routing enabled"}
        </span>

        <button
          type="button"
          disabled={busy || !objective.trim()}
          onClick={() =>
            void onStart(objective.trim(), selected)
          }
          className="group flex cursor-pointer items-center gap-4 bg-accent px-6 py-4 font-bold text-black transition-colors hover:bg-white disabled:cursor-not-allowed disabled:opacity-50 rounded-lg"
        >
          {busy ? "Audit running" : "Initiate audit"}

          {busy ? (
            <LoaderCircle size={20} className="animate-spin" />
          ) : (
            <ArrowUpRight
              size={20}
              className="transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
            />
          )}
        </button>
      </div>
    </section>
  );
}