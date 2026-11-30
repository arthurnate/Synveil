export interface Repository {
  repository_id: string;
  url: string;
  owner: string;
  name: string;
  commit_hash: string;
  total_files: number;
  total_lines: number;
  total_chunks: number;
  indexing_time: number;
  status: string;
}

export interface RepositoryRequest {
  url: string;
}

export type AgentName =
  | "architecture"
  | "security"
  | "code_quality";

export type AuditStatus =
  | "pending"
  | "running"
  | "completed"
  | "partial"
  | "error";

export type Severity =
  | "critical"
  | "high"
  | "medium"
  | "low"
  | "info";

export type AuditMode =
  | "comprehensive"
  | "security"
  | "architecture"
  | "code_quality"
  | "custom";

export interface AuditFinding {
  title: string;
  category: AgentName;
  severity: Severity;
  file_path: string;
  line_number: number | null;
  description: string;
  recommendation: string;
}

export interface EvidenceValidation {
  valid: boolean;
  file_exists: boolean;
  line_valid: boolean | null;
  reason: string;
  source_excerpt: string | null;
  start_line: number | null;
  end_line: number | null;
}

export interface VerificationDecision {
  verdict: "confirmed" | "rejected" | "uncertain";
  confidence: "high" | "medium" | "low";
  reason: string;
  corrected_finding: AuditFinding | null;
}

export interface VerifiedFinding {
  original_finding: AuditFinding;
  evidence: EvidenceValidation;
  decision: VerificationDecision;
  verification_attempts: number;
  additional_evidence: Record<string, unknown>[];
}

export interface Audit {
  audit_id: string;
  repository_id: string;
  objective: string;
  status: AuditStatus;
  created_at: string;
  completed_at: string | null;
  execution_time: number | null;
  completed_agents: AgentName[];
  findings: AuditFinding[];
  verified_findings: VerifiedFinding[];
  final_findings: AuditFinding[];
  verification_summary: Record<string, unknown>;
  error: string | null;
  audit_mode: AuditMode;
}

export type AuditEventType =
  | "audit_started"
  | "supervisor_decision"
  | "agent_completed"
  | "verification_completed"
  | "audit_completed"
  | "audit_failed";

export interface AuditEvent {
  id: number;
  type: AuditEventType;
  timestamp: string;
  data: Record<string, unknown>;
}

