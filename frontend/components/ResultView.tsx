"use client";

import { 
  CheckCircle2, 
  Sparkles, 
  FileCheck, 
  ExternalLink, 
  BookOpen, 
  Layers, 
  ArrowLeft,
  Share2,
  Copy,
  Check,
  FileSpreadsheet,
  Download
} from "lucide-react";
import { useState } from "react";
import { Task, Source, Artifact } from "@/types";
import { cn } from "@/lib/utils";

interface ResultViewProps {
  task: Task;
  onBackToComposer: () => void;
}

export function ResultView({ task, onBackToComposer }: ResultViewProps) {
  const [copied, setCopied] = useState(false);
  const final = task.final_response;
  const ver = task.verification_result;

  const handleCopy = () => {
    if (!final) return;
    const textToCopy = `${final.answer}\n\nKey Findings:\n${final.key_findings.map((f) => `- ${f}`).join("\n")}`;
    navigator.clipboard.writeText(textToCopy);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="max-w-5xl mx-auto w-full py-3 sm:py-6 space-y-4 sm:space-y-6">
      {/* Top Action Bar */}
      <div className="flex items-center justify-between">
        <button
          onClick={onBackToComposer}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-surface-100 hover:bg-surface-200 text-zinc-300 text-xs transition border border-surface-border"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>New Task</span>
        </button>

        <div className="flex items-center gap-2">
          <button
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-surface-100 hover:bg-surface-200 text-zinc-300 text-xs transition border border-surface-border"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
            <span>{copied ? "Copied" : "Copy Summary"}</span>
          </button>
        </div>
      </div>

      {/* Main Executive Result Card */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl glow-border space-y-5">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-4 border-b border-surface-border">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
              <CheckCircle2 className="w-4 h-4" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-mono tracking-wider text-emerald-400 font-semibold">
                Verified Delivery
              </span>
              <h3 className="text-base font-bold text-white">Executive Synthesis</h3>
            </div>
          </div>

          {ver && (
            <div className="flex items-center gap-2 px-3 py-1 rounded-xl bg-purple-500/10 border border-purple-500/20 text-purple-300 text-xs font-mono">
              <FileCheck className="w-3.5 h-3.5 text-purple-400" />
              <span>Critic Verification: {ver.status} ({Math.round(ver.score * 100)}%)</span>
            </div>
          )}
        </div>

        {/* Answer */}
        <div>
          <h4 className="text-lg sm:text-xl md:text-2xl font-bold text-white leading-relaxed mb-4">
            {final?.answer || "Task execution finished."}
          </h4>

          {/* Key Findings List */}
          {final?.key_findings && final.key_findings.length > 0 && (
            <div className="space-y-2.5 pt-2">
              <span className="text-xs uppercase font-mono tracking-wider text-zinc-400 block mb-1">
                Key Empirical Findings
              </span>
              {final.key_findings.map((finding, idx) => (
                <div
                  key={idx}
                  className="flex items-start gap-2.5 p-3.5 rounded-xl bg-surface-100/60 border border-surface-border text-xs leading-relaxed text-zinc-200"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 mt-2 flex-shrink-0" />
                  <span>{finding}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Verification Checklist */}
        {ver?.reasons && ver.reasons.length > 0 && (
          <div className="p-4 rounded-xl bg-surface-100/40 border border-surface-border space-y-2">
            <span className="text-[11px] uppercase font-mono tracking-wider text-zinc-400 block">
              Critic Verification Checklist
            </span>
            <ul className="space-y-1.5 text-xs text-zinc-300">
              {ver.reasons.map((r, i) => (
                <li key={i} className="flex items-center gap-2">
                  <Check className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" />
                  <span>{r}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Traceable Sources & Evidence Panel */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-surface-border">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <BookOpen className="w-4 h-4 text-cyan-400" />
            <span>Traceable Evidence & Citations</span>
          </div>
          <span className="text-xs font-mono text-zinc-400">
            {task.sources.length} Grounded References
          </span>
        </div>

        {task.sources.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {task.sources.map((src, idx) => (
              <div
                key={src.id || idx}
                className="p-4 rounded-xl bg-surface-100/60 border border-surface-border hover:border-surface-300 transition text-xs space-y-2"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-surface-200 text-indigo-300">
                    {src.source_type}
                  </span>
                  <span className="text-[10px] font-mono text-zinc-400">
                    Score: {Math.round(src.confidence_score * 100)}%
                  </span>
                </div>

                <div className="font-semibold text-zinc-100 flex items-center justify-between gap-2">
                  <span className="truncate">{src.title}</span>
                  {src.url && (
                    <a
                      href={src.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-cyan-400 hover:text-cyan-300 flex-shrink-0"
                    >
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>

                {src.page_number && (
                  <div className="text-[11px] font-mono text-indigo-400">
                    Provenance: Page {src.page_number}
                  </div>
                )}

                <p className="text-xs text-zinc-300 leading-relaxed bg-surface-200/50 p-2 rounded-lg font-mono text-[11px]">
                  &ldquo;{src.snippet}&rdquo;
                </p>
              </div>
            ))}
          </div>
        ) : (
          <div className="p-4 rounded-xl bg-surface-100/30 text-center text-xs text-zinc-400">
            No external sources attached to this direct response.
          </div>
        )}
      </div>

      {/* Execution Metrics Footer Banner */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="p-4 rounded-xl glass-panel-subtle text-center">
          <span className="text-[10px] font-mono uppercase text-zinc-400 block mb-1">Steps Planned</span>
          <span className="text-lg font-bold text-white">{task.steps_total || 1}</span>
        </div>
        <div className="p-4 rounded-xl glass-panel-subtle text-center">
          <span className="text-[10px] font-mono uppercase text-zinc-400 block mb-1">Status</span>
          <span className="text-lg font-bold text-emerald-400">{task.status}</span>
        </div>
        <div className="p-4 rounded-xl glass-panel-subtle text-center">
          <span className="text-[10px] font-mono uppercase text-zinc-400 block mb-1">Evidence Records</span>
          <span className="text-lg font-bold text-cyan-400">{task.sources.length}</span>
        </div>
        <div className="p-4 rounded-xl glass-panel-subtle text-center">
          <span className="text-[10px] font-mono uppercase text-zinc-400 block mb-1">Critic Verification</span>
          <span className="text-lg font-bold text-purple-400">{ver?.status || "PASS"}</span>
        </div>
      </div>
    </div>
  );
}
