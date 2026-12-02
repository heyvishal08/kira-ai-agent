"use client";

import { useEffect, useState } from "react";
import {
  CheckCircle2,
  Cpu,
  GitBranch,
  ListChecks,
  Play,
  RotateCcw,
  ScanSearch,
  ShieldAlert,
  ShieldCheck,
  Wrench,
  X,
  FileCheck,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { DEMOS, TOOLS } from "@/lib/catalog";
import { Button } from "@/components/ui";

interface ArchitectureTourModalProps {
  isOpen: boolean;
  onClose: () => void;
  onLaunchDemo?: (prompt: string, tools: string[]) => void;
}

const TABS = [
  { id: "pipeline", label: "Pipeline" },
  { id: "safety", label: "Safety & verification" },
  { id: "stack", label: "Tech stack" },
] as const;

const PHASES = [
  { icon: ScanSearch, title: "Understand", text: "An intent analyzer reads the goal, extracts entities and decides how complex it is." },
  { icon: ListChecks, title: "Plan", text: "The planner turns it into typed, ordered steps, each bound to a specific tool." },
  { icon: ShieldAlert, title: "Gate", text: "Steps that act outside the sandbox (like email) pause until a human approves." },
  { icon: Wrench, title: "Execute", text: "Tools run in isolated processes with timeouts, memory caps and input validation." },
  { icon: FileCheck, title: "Draft", text: "The model writes an answer using only the tool output it was given." },
  { icon: ShieldCheck, title: "Verify", text: "A critic checks every figure and claim against that output, and asks for a rewrite if needed." },
];

const STACK = [
  ["Backend", "FastAPI · Python 3.13 · async SQLAlchemy"],
  ["LLM", "Groq (Llama 3 / GPT-OSS) behind a provider interface"],
  ["Storage", "SQLite for local dev · PostgreSQL + pgvector in production"],
  ["Retrieval", "RAGForge: chunking, embeddings and page-level provenance"],
  ["Streaming", "Server-Sent Events for live task progress"],
  ["Frontend", "Next.js 14 · React 18 · Tailwind CSS"],
  ["Quality", "Pytest suite + scenario benchmarks in /evaluation"],
];

export function ArchitectureTourModal({ isOpen, onClose, onLaunchDemo }: ArchitectureTourModalProps) {
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("pipeline");

  useEffect(() => {
    if (!isOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const flagship = DEMOS[0];

  return (
    <div
      className="fixed inset-0 z-50 flex items-end sm:items-center justify-center sm:p-6 bg-black/70 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="tour-title"
        onClick={(e) => e.stopPropagation()}
        className="w-full sm:max-w-3xl max-h-[92vh] flex flex-col bg-surface-50 border border-surface-border rounded-t-2xl sm:rounded-2xl shadow-2xl animate-fade-in"
      >
        {/* Header */}
        <div className="flex items-start justify-between gap-4 px-6 pt-6">
          <div>
            <h2 id="tour-title" className="text-lg font-semibold text-white">
              How KIRA works
            </h2>
            <p className="mt-1 text-sm text-zinc-400">
              An agent that plans, uses real tools and checks its own answers before showing them to you.
            </p>
          </div>
          <button
            onClick={onClose}
            className="w-8 h-8 -mr-2 rounded-md flex items-center justify-center text-zinc-400 hover:text-white hover:bg-surface-200"
            aria-label="Close"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Tabs */}
        <div className="px-6 mt-5 border-b border-surface-border flex gap-5 overflow-x-auto no-scrollbar">
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setTab(t.id)}
              className={cn(
                "pb-3 -mb-px text-sm whitespace-nowrap border-b-2 transition-colors",
                tab === t.id ? "border-indigo-400 text-white" : "border-transparent text-zinc-500 hover:text-zinc-300"
              )}
            >
              {t.label}
            </button>
          ))}
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          {tab === "pipeline" && (
            <ol className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {PHASES.map((p, i) => (
                <li key={p.title} className="flex gap-3 rounded-lg border border-surface-border bg-surface-100/50 p-4">
                  <div className="w-8 h-8 rounded-md bg-indigo-500/10 text-indigo-300 flex items-center justify-center flex-shrink-0">
                    <p.icon className="w-4 h-4" />
                  </div>
                  <div>
                    <div className="text-sm font-medium text-zinc-100">
                      <span className="text-zinc-600 font-mono text-xs mr-1.5">{i + 1}</span>
                      {p.title}
                    </div>
                    <p className="mt-1 text-xs text-zinc-400 leading-relaxed">{p.text}</p>
                  </div>
                </li>
              ))}
            </ol>
          )}

          {tab === "safety" && (
            <div className="space-y-6">
              <section>
                <h3 className="text-sm font-medium text-zinc-100 flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" /> The critic agent
                </h3>
                <ul className="mt-3 space-y-2 text-sm text-zinc-400">
                  {[
                    "Every number in the answer must appear in the tool output (a deterministic check).",
                    "A second model pass reviews each claim against the raw observations.",
                    "Failed steps, missing sources and partial answers lower the verdict instead of being hidden.",
                  ].map((s) => (
                    <li key={s} className="flex gap-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-400/80 flex-shrink-0 mt-0.5" />
                      {s}
                    </li>
                  ))}
                </ul>
              </section>

              <section>
                <h3 className="text-sm font-medium text-zinc-100 flex items-center gap-2">
                  <RotateCcw className="w-4 h-4 text-amber-400" /> Self-correction
                </h3>
                <p className="mt-2 text-sm text-zinc-400 leading-relaxed">
                  A failed tool call is classified (timeout, network, bad input…) and retried once when that can help.
                  If the critic flags the draft, KIRA rewrites it once using the critic’s feedback. If evidence is
                  still missing, the answer says so rather than filling the gap.
                </p>
              </section>

              <section>
                <h3 className="text-sm font-medium text-zinc-100 flex items-center gap-2">
                  <Wrench className="w-4 h-4 text-indigo-300" /> {TOOLS.length} sandboxed tools
                </h3>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {TOOLS.map((t) => (
                    <span
                      key={t.id}
                      className="inline-flex items-center gap-1.5 rounded-md border border-surface-border bg-surface-100 px-2.5 py-1 text-xs text-zinc-300"
                    >
                      <t.icon className="w-3.5 h-3.5 text-zinc-500" />
                      {t.label}
                    </span>
                  ))}
                </div>
              </section>
            </div>
          )}

          {tab === "stack" && (
            <dl className="divide-y divide-surface-border rounded-lg border border-surface-border">
              {STACK.map(([k, v]) => (
                <div key={k} className="flex flex-col sm:flex-row sm:items-center gap-1 sm:gap-6 px-4 py-3">
                  <dt className="text-xs text-zinc-500 sm:w-24 flex-shrink-0 flex items-center gap-1.5">
                    {k === "Backend" ? <Cpu className="w-3.5 h-3.5" /> : k === "Quality" ? <GitBranch className="w-3.5 h-3.5" /> : null}
                    {k}
                  </dt>
                  <dd className="text-sm text-zinc-200">{v}</dd>
                </div>
              ))}
            </dl>
          )}
        </div>

        {/* Footer */}
        <div className="flex flex-col-reverse sm:flex-row sm:items-center justify-between gap-3 px-6 py-4 border-t border-surface-border">
          <span className="text-xs text-zinc-500">Press Esc to close</span>
          <div className="flex gap-2">
            <Button variant="ghost" onClick={onClose}>
              Close
            </Button>
            {onLaunchDemo && (
              <Button variant="primary" icon={Play} onClick={() => onLaunchDemo(flagship.prompt, flagship.tools)}>
                Try a demo
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
