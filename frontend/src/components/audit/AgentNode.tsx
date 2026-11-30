"use client";

import {
  Handle,
  Position,
  type Node,
  type NodeProps,
} from "@xyflow/react";

import {
  Network,
  ShieldCheck,
  CodeXml,
  Workflow,
  ScanSearch,
  Check,
  LoaderCircle,
} from "lucide-react";

import type { NodeStatus } from "@/lib/audit_state";

export type AgentNodeData = {
  label: string;
  role: string;
  status: NodeStatus;
  findings?: number;
};

export type AgentFlowNode = Node<AgentNodeData, "agent">;

const icons = {
  supervisor: Workflow,
  architecture: Network,
  security: ShieldCheck,
  code_quality: CodeXml,
  verification: ScanSearch,
};

export default function AgentNode({
  data,
}: NodeProps<AgentFlowNode>) {
  const Icon =
    icons[data.role as keyof typeof icons] ?? Workflow;

  const active = data.status === "active";
  const completed = data.status === "completed";

  return (
    <div
      className={`relative w-[190px] border p-4 transition-colors duration-500 ${
        active
          ? "border-accent bg-[#252d18] shadow-[0_0_25px_#d9fa5315]"
          : completed
            ? "border-accent/40 bg-surface"
            : data.status === "error"
              ? "border-red-400 bg-surface"
              : "border-white/15 bg-surface"
      } ${data.status === "skipped" ? "opacity-40" : ""}`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="!border-0 !bg-neutral-500"
        isConnectable={false}
      />

      <div className="flex items-center justify-between">
        <Icon
          size={23}
          strokeWidth={1.5}
          className={active || completed ? "text-accent" : "text-muted"}
        />

        {active ? (
          <LoaderCircle
            size={15}
            className="animate-spin text-accent"
          />
        ) : completed ? (
          <Check size={15} className="text-accent" />
        ) : (
          <span className="h-2 w-2 rounded-full bg-neutral-600" />
        )}
      </div>

      <h3 className="mt-4 text-sm font-bold">
        {data.label}
      </h3>

      <div className="mt-2 flex items-center justify-between font-mono text-[9px] uppercase tracking-wider text-muted">
        <span className={active ? "text-accent" : ""}>
          {data.status === "active" ? "Executing" : data.status}
        </span>

        {completed && data.findings !== undefined && (
          <span>{data.findings} findings</span>
        )}
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        className="!border-0 !bg-neutral-500"
        isConnectable={false}
      />
    </div>
  );
}