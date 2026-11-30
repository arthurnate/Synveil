"use client";

import { useState } from "react";
import {
  ScanLine,
  MessageSquare,
  ArrowUpRight,
} from "lucide-react";

import type { Repository } from "@/types/api";

import AuditWorkspace from "./AuditWorkspace";
import RepositoryChat from "@/components/chat/RepositoryChat";

type WorkspaceMode = "audit" | "chat";

interface Props {
  repository: Repository;
}

const modes = [
  {
    id: "audit",
    icon: ScanLine,
    title: "Repository Audit",
    description: "Autonomous multi-agent code analysis",
  },
  {
    id: "chat",
    icon: MessageSquare,
    title: "Repository Chat",
    description: "Conversational code intelligence",
  },
] as const;

export default function RepositoryWorkspace({
  repository,
}: Props) {
  const [mode, setMode] = useState<WorkspaceMode>("audit");

  return (
    <div className="space-y-12 pb-20">
      {/* Workspace mode selector */}
      <div className="mt-10">
        <div className="mb-4 font-mono text-[10px] uppercase tracking-widest text-[#929292]">
          Select workspace mode
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {modes.map((item) => {
            const active = mode === item.id;

            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setMode(item.id)}
                aria-pressed={active}
                className={`group flex items-center gap-4 border p-5 text-left transition-colors ${
                  active
                    ? "border-[#d9fa53]/60 bg-[#d9fa53]/5"
                    : "border-[#303030] bg-[#151515] hover:border-[#666]"
                }`}
              >
                <div
                  className={`flex h-12 w-12 shrink-0 items-center justify-center border ${
                    active
                      ? "border-[#d9fa53] bg-[#d9fa53] text-[#101010]"
                      : "border-[#303030] bg-[#191919] text-[#929292]"
                  }`}
                >
                  <item.icon size={22} />
                </div>

                <div className="min-w-0 flex-1">
                  <h3
                    className={`text-sm font-semibold ${
                      active
                        ? "text-[#d9fa53]"
                        : "text-[#f5f5f0]"
                    }`}
                  >
                    {item.title}
                  </h3>

                  <p className="mt-1 text-xs leading-5 text-[#929292]">
                    {item.description}
                  </p>
                </div>

                <ArrowUpRight
                  size={18}
                  className={`shrink-0 ${
                    active
                      ? "text-[#d9fa53]"
                      : "text-[#666]"
                  }`}
                />
              </button>
            );
          })}
        </div>
      </div>

      {/* Keep both workspaces mounted to preserve state */}
      <div className={mode === "audit" ? "block" : "hidden"}>
        <AuditWorkspace repository={repository} />
      </div>

      <div className={mode === "chat" ? "block" : "hidden"}>
        <RepositoryChat repository={repository} />
      </div>
    </div>
  );
}