import {
  Database,
  FileCheck,
  FileSpreadsheet,
  FileText,
  Github,
  Globe,
  Layers,
  Mail,
  Terminal,
  Wrench,
  type LucideIcon,
} from "lucide-react";

export interface ToolMeta {
  id: string;
  label: string;
  short: string;
  icon: LucideIcon;
}

/** Human-friendly names for the backend tool ids. */
export const TOOLS: ToolMeta[] = [
  { id: "python_analysis", label: "Python sandbox", short: "Python", icon: FileSpreadsheet },
  { id: "web_search", label: "Web search", short: "Web", icon: Globe },
  { id: "ragforge_retriever", label: "Document search (RAG)", short: "Documents", icon: Layers },
  { id: "sql_tool", label: "SQL (read-only)", short: "SQL", icon: Database },
  { id: "system_terminal", label: "System terminal", short: "Terminal", icon: Terminal },
  { id: "email_tool", label: "Email", short: "Email", icon: Mail },
  { id: "github_analyzer", label: "GitHub code audit", short: "GitHub", icon: Github },
  { id: "report_generator", label: "Report writer", short: "Report", icon: FileCheck },
  { id: "file_analyzer", label: "File inspector", short: "Files", icon: FileText },
];

export function getTool(id?: string | null): ToolMeta {
  const found = TOOLS.find((t) => t.id === id);
  if (found) return found;
  const pretty = (id || "tool").replace(/_/g, " ");
  return { id: id || "tool", label: pretty, short: pretty, icon: Wrench };
}

export interface DemoScenario {
  id: string;
  title: string;
  description: string;
  prompt: string;
  tools: string[];
  icon: LucideIcon;
}

export const DEMOS: DemoScenario[] = [
  {
    id: "data",
    title: "Analyze a sales dataset",
    description: "Runs real Python on a sample sales CSV to find which region drove the Q3 revenue drop.",
    prompt: "Analyze sales_q3.csv, find which region drove the Q3 revenue drop, flag anomalies, and write a short report.",
    tools: ["python_analysis", "report_generator"],
    icon: FileSpreadsheet,
  },
  {
    id: "research",
    title: "Research a topic",
    description: "Searches the web for how retrieval-augmented generation reduces hallucinations, with linked sources.",
    prompt: "Research what retrieval-augmented generation is, how it reduces hallucinations in large language models, and cite sources.",
    tools: ["web_search", "report_generator"],
    icon: Globe,
  },
  {
    id: "rag",
    title: "Ask a PDF report",
    description: "Pulls risk factors from a sample annual report (fictional company) with page references.",
    prompt: "Retrieve major corporate risk factors from Annual_Report_2025.pdf and cite specific page provenance.",
    tools: ["ragforge_retriever", "report_generator"],
    icon: Layers,
  },
  {
    id: "sql",
    title: "Query a database",
    description: "Finds top customers in a sample orders database with a safe, read-only SQL query.",
    prompt: "Which customers generated the most revenue in the orders database? Run read-only query and explain.",
    tools: ["sql_tool", "report_generator"],
    icon: Database,
  },
  {
    id: "system",
    title: "Audit this machine",
    description: "Inspects CPU, memory and disk through a sandboxed terminal that blocks risky commands.",
    prompt: "Inspect host system hardware specifications, list active workspace directories, and generate a system audit report.",
    tools: ["system_terminal", "report_generator"],
    icon: Terminal,
  },
  {
    id: "email",
    title: "Draft an email briefing",
    description: "Writes a leadership summary and stages it as a preview. Nothing is sent without approval.",
    prompt: "Draft and dispatch an executive email briefing to leadership@company.internal summarizing Q3 revenue insights.",
    tools: ["email_tool", "report_generator"],
    icon: Mail,
  },
];

export const REPO_URL = "https://github.com/heyvishal08/kira-ai-agent";
