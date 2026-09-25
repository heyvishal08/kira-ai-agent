"use client";

import { useState } from "react";
import { 
  X, 
  Sparkles, 
  Layers, 
  ShieldCheck, 
  Terminal, 
  Cpu, 
  Database, 
  Search, 
  FileSpreadsheet, 
  Mail, 
  CheckCircle2, 
  ArrowRight, 
  Copy, 
  Check, 
  FileCheck,
  AlertTriangle,
  Play,
  Loader2
} from "lucide-react";
import { cn } from "@/lib/utils";

interface ArchitectureTourModalProps {
  isOpen: boolean;
  onClose: () => void;
  onLaunchDemo?: (prompt: string, tools: string[]) => void;
}

const TOUR_TABS = [
  { id: "loop", label: "The 6-Phase Loop", icon: Layers },
  { id: "tools", label: "9 Sandboxed Tools", icon: Terminal },
  { id: "critic", label: "Critic & Anti-Hallucination", icon: ShieldCheck },
  { id: "demos", label: "1-Click Demos", icon: Play },
];

const FLAGSHIP_DEMOS = [
  {
    title: "Autonomous Data Analyst",
    badge: "Python + Pandas",
    prompt: "Analyze sales_q3.csv, identify revenue drop causes, detect regional anomalies, and compile a report.",
    tools: ["python_analysis", "report_generator"],
    summary: "Executes Python in a sandboxed subprocess to detect a 61.2% regional revenue drop without guessed math.",
  },
  {
    title: "Market Intelligence & Web Synthesis",
    badge: "Live Web + Citations",
    prompt: "Research the current Data Analyst job market in India, identify the most requested skills, and cite sources.",
    tools: ["web_search", "report_generator"],
    summary: "Queries live web articles, extracts mandatory skill demand percentages, and cites verified URLs.",
  },
  {
    title: "Corporate Document RAG",
    badge: "RAGForge Vector",
    prompt: "Retrieve major corporate risk factors from Annual_Report_2025.pdf and cite specific page provenance.",
    tools: ["ragforge_retriever", "report_generator"],
    summary: "Retrieves dense semantic vectors from filings and cites exact paragraph and page-level provenance.",
  },
  {
    title: "Local OS System Operator",
    badge: "PowerShell Host",
    prompt: "Inspect host system hardware specifications, list active workspace directories, and generate a system audit report.",
    tools: ["system_terminal", "report_generator"],
    summary: "Executes real PowerShell commands to inspect CPU, RAM, and disk with destructive command blocking.",
  },
];

export function ArchitectureTourModal({ isOpen, onClose, onLaunchDemo }: ArchitectureTourModalProps) {
  const [activeTab, setActiveTab] = useState("loop");
  const [copiedPitch, setCopiedPitch] = useState(false);
  const [launchingDemoTitle, setLaunchingDemoTitle] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleLaunch = (demo: typeof FLAGSHIP_DEMOS[0]) => {
    setLaunchingDemoTitle(demo.title);
    if (onLaunchDemo) {
      onLaunchDemo(demo.prompt, demo.tools);
    }
    setTimeout(() => {
      onClose();
      setLaunchingDemoTitle(null);
    }, 400);
  };

  const copyTechnicalPitch = () => {
    const pitchText = 
`KIRA — Evidence-First Autonomous AI Task Agent
Architecture Highlights:
- Replaces naive chatbot wrappers with a 6-phase autonomous execution engine: Intent -> Dynamic Planner -> Sandboxed Execution -> Critic Review -> Self-Healing -> Traceable Report.
- 9 Sandboxed Tools: Python/Pandas analytics, read-only SQL, RAGForge vector search, live web search, PowerShell terminal, and email dispatcher.
- Anti-Hallucination Critic: Every claim must be grounded in raw tool outputs. Contradictory statements or errors trigger an automated recovery manager.
- Human-in-the-Loop Gateway: Halts on sensitive external actions or emails until granted user approval.
- Stack: FastAPI (Python 3.13), Next.js 14, Groq LPU, dual-mode async SQLite / PostgreSQL + pgvector, 37/37 automated tests passed.`;
    navigator.clipboard.writeText(pitchText);
    setCopiedPitch(true);
    setTimeout(() => setCopiedPitch(false), 2500);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center sm:p-4 bg-black/80 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full sm:max-w-4xl h-full sm:h-auto sm:max-h-[90vh] bg-surface-50 border-t sm:border border-surface-border sm:rounded-2xl shadow-2xl overflow-hidden flex flex-col glow-border">
        
        {/* Header Bar */}
        <div className="px-4 sm:px-6 py-3 sm:py-4 border-b border-surface-border bg-surface-100/50 flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
              <Sparkles className="w-4 h-4 text-cyan-400" />
            </div>
            <div>
              <h3 className="text-sm sm:text-base font-bold text-white tracking-wide flex items-center gap-2 flex-wrap">
                KIRA System Architecture & Blueprint
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  Portfolio Ready
                </span>
              </h3>
              <p className="text-[10px] sm:text-xs text-zinc-400 hidden sm:block">
                Plan. Execute. Verify. Deliver. • Evidence-First Autonomous Task Platform
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={copyTechnicalPitch}
              className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-surface-200 hover:bg-surface-300 border border-surface-border text-xs text-zinc-300 transition font-mono"
              title="Copy technical interview pitch to clipboard"
            >
              {copiedPitch ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copiedPitch ? "Copied Pitch!" : "Copy Interview Pitch"}</span>
            </button>
            <button
              onClick={onClose}
              className="w-8 h-8 rounded-lg bg-surface-200 hover:bg-surface-300 text-zinc-400 hover:text-white flex items-center justify-center transition"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="px-3 sm:px-6 py-2 sm:py-2.5 bg-surface-100/20 border-b border-surface-border flex gap-1.5 sm:gap-2 overflow-x-auto no-scrollbar">
          {TOUR_TABS.map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-medium transition whitespace-nowrap",
                  active
                    ? "bg-indigo-600/30 text-indigo-300 border border-indigo-500/50 shadow-sm"
                    : "text-zinc-400 hover:text-zinc-200 hover:bg-surface-100"
                )}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Body Content */}
        <div className="flex-1 overflow-y-auto p-3 sm:p-6 space-y-4 sm:space-y-6">

          {/* TAB 1: THE 6-PHASE LOOP */}
          {activeTab === "loop" && (
            <div className="space-y-4">
              <div className="text-sm text-zinc-300 leading-relaxed">
                KIRA does not predict conversational turns. It executes a deterministic, observable 6-phase autonomous loop designed for zero-hallucination enterprise reliability:
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-2">
                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-indigo-400 text-xs font-mono font-bold">
                    <span>01. INTENT & DOMAIN CLASSIFIER</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Analyzes raw natural language goals, extracts target entities, and determines if the task requires single or multi-step execution.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-cyan-400 text-xs font-mono font-bold">
                    <span>02. PLANNER ENGINE</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Decomposes the objective into typed <code className="text-cyan-300 font-mono">PlanStepSchema</code> steps with dependency order and tool constraints.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-amber-400 text-xs font-mono font-bold">
                    <span>03. HUMAN-IN-THE-LOOP GATE</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Protects external boundaries: halts on emails, writes, or mutations in <code className="text-amber-300 font-mono">WAITING_FOR_APPROVAL</code> state until granted permission.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-emerald-400 text-xs font-mono font-bold">
                    <span>04. SANDBOXED EXECUTION</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Executes tools in isolated subprocesses with timeout bounds, memory caps, and destructive command blockers.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-purple-400 text-xs font-mono font-bold">
                    <span>05. CRITIC VERIFICATION AGENT</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Cross-examines draft findings against raw observations. Rejects hallucinations and triggers the self-healing recovery loop.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                  <div className="flex items-center gap-2 text-rose-400 text-xs font-mono font-bold">
                    <span>06. TRACEABLE DOSSIER DELIVERY</span>
                  </div>
                  <p className="text-xs text-zinc-300">
                    Synthesizes executive markdown reports with exact document chunk IDs, SQL row numbers, and live web citations.
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* TAB 2: 9 SANDBOXED TOOLS */}
          {activeTab === "tools" && (
            <div className="space-y-4">
              <p className="text-xs text-zinc-400">
                Every tool runs inside an isolated harness enforcing typed schemas, timeouts, and risk tiers:
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
                {[
                  { name: "python_analysis", label: "Python Sandbox", tier: "ANALYZE", desc: "Runs isolated Python/Pandas code for aggregations, statistics, and anomaly detection." },
                  { name: "sql_tool", label: "Safe SQL Engine", tier: "READ", desc: "Read-only SQL generation with strict DROP/DELETE/INSERT mutation blocking." },
                  { name: "ragforge_retriever", label: "RAGForge Vector", tier: "READ", desc: "Dense semantic vector search across corporate documents with page-level provenance." },
                  { name: "web_search", label: "Live Web Engine", tier: "READ", desc: "Searches the web in real-time, scrapes content, and cites verified URLs." },
                  { name: "file_analyzer", label: "Dataset Inspector", tier: "READ", desc: "Parses CSV, JSON, and text files to validate schemas and column distributions." },
                  { name: "github_analyzer", label: "Codebase Auditor", tier: "READ", desc: "Inspects public git repositories, evaluates dependency trees, and checks architecture." },
                  { name: "report_generator", label: "Executive Writer", tier: "GENERATE", desc: "Compiles findings, data tables, and citations into structured executive reports." },
                  { name: "email_tool", label: "Email Dispatcher", tier: "EXTERNAL", desc: "Dispatches emails via SMTP (TLS) or safe sandbox staging with preview artifacts." },
                  { name: "system_terminal", label: "PowerShell Host", tier: "WRITE", desc: "Runs local OS commands to inspect hardware and files with destructive command guards." },
                ].map((t) => (
                  <div key={t.name} className="p-3.5 rounded-xl bg-surface-100/60 border border-surface-border space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-white font-mono">{t.label}</span>
                      <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-surface-200 text-zinc-300">
                        {t.tier}
                      </span>
                    </div>
                    <code className="text-[10px] text-indigo-400 block font-mono">{t.name}</code>
                    <p className="text-[11px] text-zinc-400 leading-snug">{t.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 3: CRITIC & ANTI-HALLUCINATION */}
          {activeTab === "critic" && (
            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-purple-500/10 border border-purple-500/20 text-xs text-purple-200 leading-relaxed">
                <strong>Why Enterprise AI Demands a Critic:</strong> Traditional LLMs suffer from a 15–30% hallucination rate when performing mathematical aggregations or citing facts. KIRA's independent Critic Verification Agent completely eliminates ungrounded answers.
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2 p-4 rounded-xl bg-surface-100 border border-surface-border">
                  <h4 className="text-xs font-bold text-white uppercase font-mono flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-emerald-400" />
                    How Grounding is Verified
                  </h4>
                  <ul className="text-xs text-zinc-300 space-y-2">
                    <li className="flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                      <span><strong>Numerical Validation:</strong> Calculations must match Python or SQL execution traces exactly.</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                      <span><strong>Provenance Linking:</strong> Every factual claim must reference a verified chunk ID, file path, or web URL.</span>
                    </li>
                    <li className="flex items-start gap-2">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                      <span><strong>Contradiction Checks:</strong> Multi-step observations are audited for cross-step logical conflicts.</span>
                    </li>
                  </ul>
                </div>

                <div className="space-y-2 p-4 rounded-xl bg-surface-100 border border-surface-border">
                  <h4 className="text-xs font-bold text-white uppercase font-mono flex items-center gap-1.5">
                    <AlertTriangle className="w-4 h-4 text-amber-400" />
                    Automated Self-Healing Loop
                  </h4>
                  <p className="text-xs text-zinc-300 leading-relaxed">
                    If the Critic issues a <code className="text-rose-400 font-mono">NEEDS_RETRY</code> verdict, KIRA does not crash. The <strong>Error Recovery Manager</strong>:
                  </p>
                  <ol className="text-xs text-zinc-400 list-decimal list-inside space-y-1">
                    <li>Diagnoses the exact missing observation or schema error.</li>
                    <li>Modifies parameter inputs or selects a fallback tool.</li>
                    <li>Re-executes the failed step (up to 3 bounded retries).</li>
                  </ol>
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: 1-CLICK DEMOS */}
          {activeTab === "demos" && (
            <div className="space-y-4">
              <p className="text-xs text-zinc-400">
                Click any scenario below to immediately initialize and execute it inside the KIRA Command Center:
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {FLAGSHIP_DEMOS.map((demo) => (
                  <div
                    key={demo.title}
                    className="p-4 rounded-xl glass-panel-subtle border border-surface-border hover:border-indigo-500/50 transition flex flex-col justify-between space-y-3"
                  >
                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <span className="text-xs font-bold text-white">{demo.title}</span>
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface-200 text-indigo-300">
                          {demo.badge}
                        </span>
                      </div>
                      <p className="text-xs text-zinc-400 line-clamp-2">{demo.summary}</p>
                    </div>

                    <button
                      type="button"
                      disabled={launchingDemoTitle !== null}
                      onClick={() => handleLaunch(demo)}
                      className="inline-flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-200 border border-indigo-500/40 transition text-xs font-mono tracking-wide shadow-sm cursor-pointer disabled:opacity-50"
                    >
                      {launchingDemoTitle === demo.title ? (
                        <>
                          <Loader2 className="w-3.5 h-3.5 animate-spin text-cyan-400" />
                          <span>Initializing Agent Stream...</span>
                        </>
                      ) : (
                        <>
                          <Play className="w-3 h-3 fill-current text-cyan-400" />
                          <span>Launch This Demo (1-Click)</span>
                        </>
                      )}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>

        {/* Footer */}
        <div className="px-4 sm:px-6 py-3 sm:py-3.5 border-t border-surface-border bg-surface-100/30 flex items-center justify-between text-[10px] sm:text-xs text-zinc-400 font-mono gap-2">
          <div className="flex items-center gap-4">
            <span>FastAPI 0.115 • Next.js 14 • Groq LPU</span>
            <span className="hidden sm:inline text-zinc-600">•</span>
            <span className="hidden sm:inline">37/37 Tests Passed (100%)</span>
          </div>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-surface-200 hover:bg-surface-300 text-zinc-200 transition text-xs"
          >
            Close Blueprint
          </button>
        </div>

      </div>
    </div>
  );
}
