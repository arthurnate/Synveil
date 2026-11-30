import type { AuditEvent, AgentName } from "@/types/api";

export type NodeStatus =
  | "idle"
  | "active"
  | "completed"
  | "skipped"
  | "error";

export interface AgentState {
  status: NodeStatus;
  findings: number;
}

export function deriveAuditState(events: AuditEvent[]) {
  const agents: Record<AgentName, AgentState> = {
    architecture: { status: "idle", findings: 0 },
    security: { status: "idle", findings: 0 },
    code_quality: { status: "idle", findings: 0 },
  };

  let supervisor: NodeStatus = "idle";
  let verification: NodeStatus = "idle";
  let activeAgent: AgentName | null = null;
  let reason = "";
  let task = "";
  let finished = false;

  for (const event of events) {
    switch (event.type) {
      case "audit_started":
        supervisor = "active";
        break;

      case "supervisor_decision": {
        reason = String(event.data.reason ?? "");
        task = String(event.data.task ?? "");

        const next = String(event.data.next_agent);

        if (next === "finish") {
          supervisor = "completed";
          activeAgent = null;
          verification = "active";

          for (const agent of Object.values(agents)) {
            if (agent.status === "idle") {
              agent.status = "skipped";
            }
          }
        } else if (
          Object.prototype.hasOwnProperty.call(agents, next)
        ) {
          activeAgent = next as AgentName;
          supervisor = "completed";
          agents[activeAgent].status = "active";
        }

        break;
      }

      case "agent_completed": {
        const agent = event.data.agent as AgentName;

        if (agents[agent]) {
          agents[agent] = {
            status: "completed",
            findings: Number(event.data.findings_count ?? 0),
          };
        }

        activeAgent = null;
        supervisor = "active";
        break;
      }

      case "verification_completed":
        supervisor = "completed";
        verification = "completed";
        break;

      case "audit_completed":
        finished = true;
        supervisor = "completed";
        activeAgent = null;

        for (const agent of Object.values(agents)) {
          if (agent.status === "idle") {
            agent.status = "skipped";
          }
        }

        break;

      case "audit_failed":
        finished = true;

        if (activeAgent) {
          agents[activeAgent].status = "error";
        }

        if (verification === "active") {
          verification = "error";
        }

        if (supervisor === "active") {
          supervisor = "error";
        }

        activeAgent = null;
        break;
    }
  }

  return {
    agents,
    supervisor,
    verification,
    activeAgent,
    reason,
    task,
    finished,
  };
}