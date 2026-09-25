"use client";

import { useState } from "react";
import { 
  Sparkles, 
  Send, 
  FileSpreadsheet, 
  Search, 
  FileText, 
  Database, 
  Github, 
  ShieldAlert, 
  Loader2,
  Mail,
  Terminal,
  Play,
  CornerDownLeft
} from "lucide-react";
import { cn } from "@/lib/utils";

interface TaskComposerProps {
  onTaskCreated: (taskId: string) => void;
  onLaunchDemo?: (prompt: string, tools: string[]) => void;
}

const DEMO_TEMPLATES = [
  {
    id: "data",
    title: "Autonomous Data Analyst",
    icon: FileSpreadsheet,
    prompt: "Analyze sales_q3.csv, identify revenue drop causes, detect regional anomalies, and compile a report.",
    tool: "python_analysis",
    badge: "Python + Pandas",
    accent: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20",
    desc: "Executes Python in sandboxed subprocess to detect a 61.2% regional anomaly without guessed math.",
  },
  {
    id: "research",
    title: "Market Intelligence & Web",
    icon: Search,
    prompt: "Research the current Data Analyst job market in India, identify the most requested skills, and cite sources.",
    tool: "web_search",
    badge: "Live Web + URLs",
    accent: "text-cyan-400 bg-cyan-500/10 border-cyan-500/20",
    desc: "Queries real-time web articles, extracts demand percentages, and cites verified URLs.",
  },
  {
    id: "system",
    title: "OS System Operator",
    icon: Terminal,
    prompt: "Inspect host system hardware specifications, list active workspace directories, and generate a system audit report.",
    tool: "system_terminal",
    badge: "PowerShell Host",
    accent: "text-indigo-400 bg-indigo-500/10 border-indigo-500/20",
    desc: "Runs sandboxed OS commands to inspect CPU, RAM, and disk with destructive command blocking.",
  },
  {
    id: "email",
    title: "Email Dispatcher",
    icon: Mail,
    prompt: "Draft and dispatch an executive email briefing to leadership@company.internal summarizing Q3 revenue insights.",
    tool: "email_tool",
    badge: "SMTP / Sandbox",
    accent: "text-purple-400 bg-purple-500/10 border-purple-500/20",
    desc: "Stages emails in safe sandbox preview artifacts or live SMTP with human-in-the-loop protection.",
  },
  {
    id: "rag",
    title: "Document Provenance RAG",
    icon: FileText,
    prompt: "Retrieve major corporate risk factors from Annual_Report_2025.pdf and cite specific page provenance.",
    tool: "ragforge_retriever",
    badge: "Vector + Page Provenance",
    accent: "text-blue-400 bg-blue-500/10 border-blue-500/20",
    desc: "Retrieves dense vector embeddings with exact paragraph and page-level citations.",
  },
  {
    id: "sql",
    title: "Safe SQL Query Engine",
    icon: Database,
    prompt: "Which customers generated the most revenue in the orders database? Run read-only query and explain.",
    tool: "sql_tool",
    badge: "Read-Only SQL",
    accent: "text-amber-400 bg-amber-500/10 border-amber-500/20",
    desc: "Executes read-only SQL queries with AST-level mutation blocking (DROP/DELETE blocked).",
  },
];

const AVAILABLE_TOOLS = [
  { id: "python_analysis", name: "Python Sandbox" },
  { id: "web_search", name: "Live Web" },
  { id: "ragforge_retriever", name: "RAGForge Vector" },
  { id: "sql_tool", name: "Safe SQL Engine" },
  { id: "system_terminal", name: "PowerShell Host" },
  { id: "email_tool", name: "Email Dispatcher" },
  { id: "github_analyzer", name: "Code Auditor" },
  { id: "report_generator", name: "Executive Report" },
];

export function TaskComposer({ onTaskCreated, onLaunchDemo }: TaskComposerProps) {
  const [goal, setGoal] = useState("");
  const [selectedTools, setSelectedTools] = useState<string[]>([]);
  const [requireApproval, setRequireApproval] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [launchingDemoId, setLaunchingDemoId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const toggleTool = (toolId: string) => {
    setSelectedTools((prev) =>
      prev.includes(toolId) ? prev.filter((t) => t !== toolId) : [...prev, toolId]
    );
  };

  const handleSelectTemplate = (templatePrompt: string, tool: string) => {
    setGoal(templatePrompt);
    if (!selectedTools.includes(tool)) {
      setSelectedTools([tool, "report_generator"]);
    }
  };

  const handleRunTemplate = async (templateId: string, templatePrompt: string, tool: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setLaunchingDemoId(templateId);
    setError(null);
    try {
      if (onLaunchDemo) {
        onLaunchDemo(templatePrompt, [tool, "report_generator"]);
        return;
      }

      setGoal(templatePrompt);
      setSelectedTools([tool, "report_generator"]);
      await dispatchTask(templatePrompt, [tool, "report_generator"], requireApproval);
    } catch (err: any) {
      setError(err.message || "Failed to launch demo");
      setLaunchingDemoId(null);
    }
  };

  const dispatchTask = async (taskGoal: string, tools?: string[], approval: boolean = false) => {
    setSubmitting(true);
    setError(null);
    try {
      const res = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          goal: taskGoal.trim(),
          preferred_tools: tools && tools.length > 0 ? tools : undefined,
          require_approval: approval,
        }),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || errData.message || `Server responded with code ${res.status}`);
      }

      const data = await res.json();
      onTaskCreated(data.id);
    } catch (err: any) {
      setError(err.message || "Failed to create task");
    } finally {
      setSubmitting(false);
      setLaunchingDemoId(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!goal.trim() || submitting) return;
    await dispatchTask(goal, selectedTools, requireApproval);
  };

  return (
    <div className="max-w-4xl mx-auto w-full py-1 sm:py-2 space-y-4 sm:space-y-6 animate-in fade-in duration-300">
      
      {/* Flagship 1-Click Interactive Demo Hero Banner */}
      <div className="relative overflow-hidden rounded-2xl border border-indigo-500/30 bg-gradient-to-r from-indigo-950/60 via-[#0E121E]/90 to-cyan-950/40 p-4 sm:p-5 md:p-6 backdrop-blur-xl glow-border shadow-xl shadow-indigo-950/20">
        <div className="relative z-10 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1.5 max-w-xl">
            <div className="inline-flex items-center gap-2 px-2.5 py-0.5 rounded-full bg-indigo-500/20 border border-indigo-500/40 text-[11px] font-mono text-indigo-300">
              <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-ping" />
              <span>Flagship Interactive Demo</span>
            </div>
            <h3 className="text-base md:text-lg font-bold text-white tracking-tight flex items-center gap-2">
              Autonomous Data Analyst & Anomaly Detector
            </h3>
            <p className="text-xs text-zinc-300 leading-relaxed">
              Executes sandboxed Python + Pandas to analyze <code className="text-cyan-300 font-mono">sales_q3.csv</code>, identifies the 61.2% regional revenue drop, grounds every number with the Critic, and streams the verified report in real-time.
            </p>
          </div>

          <button
            type="button"
            id="launch-flagship-demo-btn"
            disabled={submitting || launchingDemoId !== null}
            onClick={(e) => handleRunTemplate(
              "flagship",
              "Analyze sales_q3.csv, identify revenue drop causes, detect regional anomalies, and compile a report.",
              "python_analysis",
              e
            )}
            className="inline-flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 hover:from-indigo-500 hover:to-cyan-500 active:scale-[0.98] text-white text-xs font-semibold tracking-wide uppercase font-mono shadow-lg shadow-indigo-600/30 border border-white/20 transition-all flex-shrink-0 cursor-pointer disabled:opacity-50"
          >
            {launchingDemoId === "flagship" ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin text-cyan-300" />
                <span>Launching Agent...</span>
              </>
            ) : (
              <>
                <Play className="w-3.5 h-3.5 fill-current text-cyan-300" />
                <span>Launch Demo (1-Click)</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Main Goal Composer Card */}
      <form onSubmit={handleSubmit} className="glass-panel p-4 sm:p-6 rounded-2xl glow-border space-y-4 sm:space-y-5 bg-[#0C0E14]/90 backdrop-blur-xl border border-white/[0.08]">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-[11px] uppercase font-mono tracking-wider text-zinc-400 font-semibold">
              Natural Language Objective
            </span>
          </div>
          <span className="text-[10px] font-mono text-zinc-500 hidden sm:inline">
            Decomposed into typed plan steps • Anti-hallucination Critic active
          </span>
        </div>

        <div className="relative">
          <textarea
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            onKeyDown={(e) => {
              if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            placeholder="Describe what KIRA should accomplish, or select a demo below (e.g. 'Analyze sales_q3.csv, find regional anomalies and cite findings')..."
            rows={4}
            className="w-full bg-[#111420]/80 border border-white/[0.08] rounded-xl p-4 text-sm text-zinc-100 placeholder:text-zinc-500 focus:outline-none focus:ring-1 focus:ring-indigo-500/50 focus:border-indigo-500/60 transition resize-none leading-relaxed"
          />
          <div className="absolute right-3 bottom-3 hidden sm:flex items-center gap-1.5 text-[11px] font-mono text-zinc-500 pointer-events-none">
            <span className="px-1.5 py-0.5 rounded bg-surface-200 border border-white/[0.05]">⌘/Ctrl</span>
            <span className="px-1.5 py-0.5 rounded bg-surface-200 border border-white/[0.05]">↵</span>
            <span className="text-[10px]">to execute</span>
          </div>
        </div>

        {/* Target Tools Selection Chips */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] uppercase font-mono tracking-wider text-zinc-400">
              Target Tools (Optional Constraint)
            </span>
            {selectedTools.length > 0 && (
              <button
                type="button"
                onClick={() => setSelectedTools([])}
                className="text-[10px] font-mono text-zinc-500 hover:text-zinc-300 transition"
              >
                Clear all ({selectedTools.length})
              </button>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            {AVAILABLE_TOOLS.map((t) => {
              const active = selectedTools.includes(t.id);
              return (
                <button
                  type="button"
                  key={t.id}
                  onClick={() => toggleTool(t.id)}
                  className={cn(
                    "px-3 py-1.5 rounded-lg text-xs font-mono transition-all border flex items-center gap-1.5",
                    active
                      ? "bg-indigo-600/30 border-indigo-500 text-indigo-300 shadow-sm shadow-indigo-600/20"
                      : "bg-[#111420]/60 border-white/[0.06] text-zinc-400 hover:text-zinc-200 hover:border-white/[0.12]"
                  )}
                >
                  <span className={cn("w-1.5 h-1.5 rounded-full transition-colors", active ? "bg-cyan-400 shadow-[0_0_6px_#22d3ee]" : "bg-zinc-600")} />
                  <span>{t.name}</span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Action Row */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-3 border-t border-white/[0.06]">
          <label className="flex items-center gap-2.5 cursor-pointer text-xs text-zinc-300 group">
            <input
              type="checkbox"
              checked={requireApproval}
              onChange={(e) => setRequireApproval(e.target.checked)}
              className="rounded bg-surface-100 border-white/[0.12] text-indigo-600 focus:ring-indigo-500 transition cursor-pointer"
            />
            <span className="flex items-center gap-1.5">
              <ShieldAlert className="w-3.5 h-3.5 text-amber-400 group-hover:scale-110 transition-transform" />
              <span>Require human approval for external actions</span>
            </span>
          </label>

          <button
            type="submit"
            id="execute-goal-btn"
            disabled={!goal.trim() || submitting}
            className="inline-flex items-center justify-center gap-2 px-6 py-2.5 rounded-xl bg-gradient-to-r from-indigo-600 to-indigo-500 hover:from-indigo-500 hover:to-indigo-400 disabled:opacity-40 disabled:cursor-not-allowed text-white text-xs font-medium transition shadow-lg shadow-indigo-600/25 active:scale-[0.98] cursor-pointer"
          >
            {submitting ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Initializing Agent...</span>
              </>
            ) : (
              <>
                <Send className="w-3.5 h-3.5" />
                <span>Execute Objective</span>
              </>
            )}
          </button>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center justify-between">
            <span>{error}</span>
            <button type="button" onClick={() => setError(null)} className="text-rose-400 hover:text-rose-200">×</button>
          </div>
        )}
      </form>

      {/* 6 Curated 1-Click Demo Scenarios */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-[11px] uppercase font-mono tracking-wider text-zinc-400 font-semibold">
              Curated 1-Click Demo Scenarios
            </span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface-200 text-zinc-400">
              6 Ready
            </span>
          </div>
          <span className="text-[10px] font-mono text-zinc-500">
            Click 'Launch Demo' to run immediately
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {DEMO_TEMPLATES.map((tpl) => {
            const Icon = tpl.icon;
            const isLaunchingThis = launchingDemoId === tpl.id;
            return (
              <div
                key={tpl.id}
                onClick={() => handleSelectTemplate(tpl.prompt, tpl.tool)}
                className="group relative text-left p-4 rounded-xl bg-[#0D0F17]/80 hover:bg-[#121624] border border-white/[0.06] hover:border-indigo-500/30 transition-all duration-200 cursor-pointer flex flex-col justify-between space-y-3 shadow-sm hover:shadow-md"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div className="w-7 h-7 rounded-lg bg-surface-100 border border-white/[0.06] flex items-center justify-center text-indigo-400 group-hover:text-indigo-300 transition-colors">
                      <Icon className="w-3.5 h-3.5" />
                    </div>
                    <span className={cn("text-[10px] font-mono px-2 py-0.5 rounded border", tpl.accent)}>
                      {tpl.badge}
                    </span>
                  </div>
                  <h4 className="text-xs font-semibold text-white mb-1 group-hover:text-indigo-200 transition-colors">
                    {tpl.title}
                  </h4>
                  <p className="text-[11px] text-zinc-400 line-clamp-2 leading-relaxed">
                    {tpl.desc}
                  </p>
                </div>

                <div className="pt-2.5 border-t border-white/[0.04] flex items-center justify-between">
                  <span className="text-[10px] text-zinc-500 group-hover:text-zinc-300 transition-colors">
                    Click to inspect prompt
                  </span>
                  <button
                    type="button"
                    disabled={isLaunchingThis}
                    onClick={(e) => handleRunTemplate(tpl.id, tpl.prompt, tpl.tool, e)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/40 text-indigo-300 border border-indigo-500/30 text-[10px] font-mono transition shadow-sm active:scale-95 disabled:opacity-50"
                  >
                    {isLaunchingThis ? (
                      <>
                        <Loader2 className="w-3 h-3 animate-spin text-cyan-300" />
                        <span>Launching...</span>
                      </>
                    ) : (
                      <>
                        <Play className="w-2.5 h-2.5 fill-current text-cyan-400" />
                        <span>Launch Demo</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
