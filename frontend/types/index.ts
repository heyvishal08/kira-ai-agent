export type TaskStatus =
  | "PENDING"
  | "PLANNING"
  | "WAITING_FOR_APPROVAL"
  | "EXECUTING"
  | "VERIFYING"
  | "RETRYING"
  | "COMPLETED"
  | "FAILED"
  | "CANCELLED";

export type StepStatus = "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "SKIPPED";

export interface TaskStep {
  id: string;
  task_id: string;
  step_order: number;
  description: string;
  tool_name?: string | null;
  input_params?: Record<string, any> | null;
  output_data?: Record<string, any> | null;
  status: StepStatus;
  retry_count: number;
  execution_time_seconds: number;
  created_at: string;
}

export interface TaskEvent {
  id: string;
  task_id: string;
  event_type: string;
  summary: string;
  payload?: Record<string, any> | null;
  step_id?: string | null;
  timestamp: string;
}

export interface Source {
  id?: string;
  claim?: string | null;
  source_type: "document" | "web" | "database" | "python";
  title: string;
  url?: string | null;
  document_id?: string | null;
  page_number?: number | null;
  chunk_id?: string | null;
  snippet: string;
  confidence_score: number;
}

export interface Artifact {
  id?: string;
  title: string;
  artifact_type: string;
  file_path?: string | null;
  content?: string | null;
  artifact_metadata?: Record<string, any> | null;
}

export interface Task {
  id: string;
  goal: string;
  status: TaskStatus;
  current_step: number;
  steps_total: number;
  requires_approval: boolean;
  plan_data?: {
    goal: string;
    complexity: string;
    steps: Array<{
      id: number;
      description: string;
      tool: string;
    }>;
    rationale?: string;
  } | null;
  final_response?: {
    answer: string;
    key_findings: string[];
    evidence: Source[];
    artifacts: Artifact[];
    execution_summary: Record<string, any>;
  } | null;
  verification_result?: {
    status: "PASS" | "FAIL" | "NEEDS_RETRY" | "UNVERIFIED";
    score: number;
    reasons: string[];
    missing_sources?: string[];
    suggested_action?: string | null;
  } | null;
  error_summary?: string | null;
  steps: TaskStep[];
  events: TaskEvent[];
  sources: Source[];
  artifacts: Artifact[];
  created_at: string;
  updated_at: string;
}

export interface ToolDefinition {
  name: string;
  description: string;
  category: string;
  risk_level: string;
  status: string;
  usage_count: number;
  last_used?: string | null;
  input_schema: Record<string, any>;
}

export interface DocumentItem {
  id: string;
  filename: string;
  original_filename: string;
  mime_type: string;
  file_size_bytes: number;
  status: string;
  chunk_count: number;
  doc_metadata?: Record<string, any> | null;
  created_at: string;
}

export interface EvaluationScenario {
  id: string;
  name: string;
  category: string;
  goal_prompt: string;
  expected_tools: string[];
}
