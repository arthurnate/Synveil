"use client";

import { useMemo } from "react";

import {
  ReactFlow,
  Background,
  BackgroundVariant,
  Controls,
  MarkerType,
  type Edge,
} from "@xyflow/react";

import "@xyflow/react/dist/style.css";

import AgentNode, { type AgentFlowNode } from "./AgentNode";
import { deriveAuditState } from "@/lib/audit_state";
import type { AuditEvent, AgentName } from "@/types/api";

const nodeTypes = {
  agent: AgentNode,
};

const specialists: AgentName[] = [
  "architecture",
  "security",
  "code_quality",
];

export default function AgentGraph({
  events,
}: {
  events: AuditEvent[];
}) {
  const state = useMemo(
    () => deriveAuditState(events),
    [events]
  );

  const nodes: AgentFlowNode[] = [
    {
      id: "supervisor",
      type: "agent",
      position: { x: 250, y: 0 },
      data: {
        label: "Supervisor",
        role: "supervisor",
        status: state.supervisor,
      },
    },

    ...specialists.map((agent, index): AgentFlowNode => ({
      id: agent,
      type: "agent",
      position: { x: index * 250, y: 180 },
      data: {
        label: {
          architecture: "Architecture",
          security: "Security",
          code_quality: "Code Quality",
        }[agent],
        role: agent,
        ...state.agents[agent],
      },
    })),

    {
      id: "verification",
      type: "agent",
      position: { x: 250, y: 360 },
      data: {
        label: "Verification",
        role: "verification",
        status: state.verification,
      },
    },
  ];

  function makeEdge(
    source: string,
    target: string,
    active: boolean
  ): Edge {
    const color = active ? "#d9fa53" : "#404040";

    return {
      id: `${source}-${target}`,
      source,
      target,
      type: "smoothstep",
      animated: active,
      style: {
        stroke: color,
        strokeWidth: active ? 2 : 1,
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color,
      },
    };
  }

  const edges: Edge[] = [
    ...specialists.map((agent) =>
      makeEdge(
        "supervisor",
        agent,
        state.activeAgent === agent
      )
    ),

    ...specialists.map((agent) =>
      makeEdge(
        agent,
        "verification",
        state.verification === "active" &&
          state.agents[agent].status === "completed"
      )
    ),
  ];

  return (
    <div className="relative h-[480px] overflow-hidden border border-white/10 bg-[#111111]">
      <div className="pointer-events-none absolute left-5 top-5 z-10 font-mono text-[10px] uppercase tracking-widest text-muted">
        FIG_02 — Agent topology
      </div>

      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.25 }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={false}
        forceColorMode="dark"
        minZoom={0.3}
        maxZoom={1.5}
        proOptions={{ hideAttribution: true }}
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="#303030"
        />

        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}