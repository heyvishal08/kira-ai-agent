"use client";

import { useState } from "react";
import {
  ArrowLeft,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronRight,
  Copy,
  ExternalLink,
  FileText,
  ListChecks,
  RotateCcw,
  ShieldCheck,
} from "lucide-react";
import { Task } from "@/types";
import { cn, formatDuration, formatRelative } from "@/lib/utils";
import { getTool } from "@/lib/catalog";
import { Badge, Button, Card, CardHeader, EmptyState, type Tone } from "@/components/ui";

interface ResultViewProps {
  task: Task;
  onBack: () => void;
  onRerun: () => void;
}

const SOURCE_TONE: Record<string, Tone> = {
  document: "indigo",
  web: "cyan",
  database: "amber",
  python: "green",
};

export function ResultView({ task, onBack, onRerun }: ResultViewProps) {
  const [copied, setCopied] = useState(false);
  const final = task.final_response;
  const ver = task.verification_result;
  const findings = final?.key_findings ?? [];
  const artifacts = task.artifacts?.length ? task.artifacts : final?.artifacts ?? [];
  const totalTime = task.steps?.reduce((acc, s) => acc + (s.execution_time_seconds || 0), 0) ?? 0;
  const verified = ver?.status === "PASS";
  const unverified = ver?.status === "UNVERIFIED";
  const verdict = !ver
    ? null
    : verified
    ? { label: "Verified", tone: "bg-emerald-500/10 text-emerald-300" }
    : unverified
    ? { label: "Unverified · general knowledge", tone: "bg-zinc-500/15 text-zinc-300" }
    : ver.status === "FAIL"
    ? { label: "Could not verify", tone: "bg-rose-500/10 text-rose-300" }
    : { label: "Needs review", tone: "bg-amber-500/10 text-amber-300" };

  const handleCopy = () => {
    if (!final) return;
    const text = `${final.answer}\n\nKey findings:\n${findings.map((f) => `- ${f}`).join("\n")}`;
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between gap-3">
        <button onClick={onBack} className="inline-flex items-center gap-1.5 text-sm text-zinc-500 hover:text-zinc-200">
          <ArrowLeft className="w-4 h-4" /> New task
        </button>
        <div className="flex gap-2">
          <Button size="sm" variant="ghost" icon={RotateCcw} onClick={onRerun}>
            Run again
          </Button>
          <Button size="sm" icon={copied ? Check : Copy} onClick={handleCopy}>
            {copied ? "Copied" : "Copy answer"}
          </Button>
        </div>
      </div>

      {/* Goal */}
      <div>
        <div className="flex flex-wrap items-center gap-2 text-xs text-zinc-500">
          <Badge tone="green">
            <CheckCircle2 className="w-3 h-3" /> Completed
          </Badge>
          <span>{formatRelative(task.created_at)}</span>
          <span>·</span>
          <span className="font-mono">{task.id.slice(0, 8)}</span>
        </div>
        <p className="mt-3 text-sm text-zinc-400 max-w-3xl">{task.goal}</p>
      </div>

      {/* Answer */}
      <Card className="overflow-hidden">
        <div className="p-6 sm:p-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs font-medium text-zinc-500">Answer</span>
            {ver && verdict && (
              <span className={cn("inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-medium", verdict.tone)}>
                <ShieldCheck className="w-3.5 h-3.5" />
                {verdict.label}
                {!unverified && <> · {Math.round(ver.score * 100)}% confidence</>}
              </span>
            )}
          </div>
          {ver && !verified && !unverified && (
            <div
              className={cn(
                "mt-4 rounded-lg border px-4 py-3 text-sm",
                ver.status === "FAIL"
                  ? "border-rose-500/25 bg-rose-500/[0.07] text-rose-100"
                  : "border-amber-500/25 bg-amber-500/[0.07] text-amber-100"
              )}
            >
              {ver.status === "FAIL"
                ? "The critic could not confirm this answer against the evidence. Treat it with caution."
                : "The critic found gaps: part of the question may be unanswered or a step failed. See the checks below."}
            </div>
          )}
          <p className="mt-3 text-lg sm:text-xl text-white leading-relaxed whitespace-pre-wrap">
            {final?.answer || "The task finished without a written answer."}
          </p>

          {(ver?.missing_sources?.length ?? 0) > 0 && (
            <ul className="mt-4 space-y-1 text-xs text-amber-200/80">
              {ver!.missing_sources!.slice(0, 5).map((m, i) => (
                <li key={i}>• {m}</li>
              ))}
            </ul>
          )}

          {findings.length > 0 && (
            <div className="mt-8">
              <h2 className="text-xs font-medium text-zinc-500 mb-3">Key findings</h2>
              <ul className="space-y-2.5">
                {findings.map((f, i) => (
                  <li key={i} className="flex gap-3 text-sm text-zinc-200 leading-relaxed">
                    <span className="mt-0.5 w-5 h-5 flex-shrink-0 rounded-full bg-indigo-500/15 text-indigo-300 text-2xs font-medium flex items-center justify-center">
                      {i + 1}
                    </span>
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {ver?.reasons && ver.reasons.length > 0 && (
          <div className="border-t border-surface-border bg-surface-100/50 px-6 sm:px-8 py-5">
            <h2 className="text-xs font-medium text-zinc-500 mb-2.5">How the critic checked this</h2>
            <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
              {ver.reasons.map((r, i) => (
                <li key={i} className="flex items-start gap-2 text-xs text-zinc-400 leading-relaxed">
                  <span className={cn("mt-1.5 w-1.5 h-1.5 rounded-full flex-shrink-0", verified ? "bg-emerald-400" : "bg-zinc-500")} />
                  {r}
                </li>
              ))}
            </ul>
          </div>
        )}
      </Card>

      {/* Metrics */}
      <dl className="grid grid-cols-2 sm:grid-cols-4 gap-px rounded-xl overflow-hidden border border-surface-border bg-surface-border">
        {[
          ["Steps", task.steps_total || task.steps?.length || 1],
          ["Sources", task.sources.length],
          ["Tool time", formatDuration(totalTime)],
          ["Confidence", ver && !unverified ? `${Math.round(ver.score * 100)}%` : "—"],
        ].map(([label, value]) => (
          <div key={label as string} className="bg-surface-50 px-5 py-4">
            <dt className="text-xs text-zinc-500">{label}</dt>
            <dd className="mt-1 text-lg font-semibold text-white tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>

      {/* Sources */}
      <Card>
        <CardHeader
          icon={BookOpen}
          title="Sources"
          description="Where each fact came from"
          action={<span className="text-xs text-zinc-500">{task.sources.length}</span>}
        />
        {task.sources.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 p-5">
            {task.sources.map((src, idx) => (
              <div key={src.id || idx} className="rounded-lg border border-surface-border bg-surface-100/60 p-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-2xs font-mono text-zinc-600">[{idx + 1}]</span>
                      <h3 className="text-sm font-medium text-zinc-100 truncate">{src.title}</h3>
                    </div>
                    <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                      <Badge tone={SOURCE_TONE[src.source_type] || "neutral"} className="capitalize">
                        {src.source_type}
                      </Badge>
                      {src.page_number && <Badge>Page {src.page_number}</Badge>}
                      <span className="text-2xs text-zinc-500">{Math.round(src.confidence_score * 100)}% match</span>
                    </div>
                  </div>
                  {src.url && (
                    <a
                      href={src.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-zinc-500 hover:text-indigo-300 flex-shrink-0"
                      aria-label="Open source"
                    >
                      <ExternalLink className="w-4 h-4" />
                    </a>
                  )}
                </div>
                <blockquote className="mt-3 border-l-2 border-surface-300 pl-3 text-xs text-zinc-400 leading-relaxed line-clamp-4">
                  {src.snippet}
                </blockquote>
              </div>
            ))}
          </div>
        ) : (
          <EmptyState
            icon={BookOpen}
            title="No external sources"
            description="This answer came directly from tool output, without documents or web pages."
            className="py-10"
          />
        )}
      </Card>

      {/* Artifacts */}
      {artifacts.length > 0 && (
        <Card>
          <CardHeader icon={FileText} title="Generated files" description="Reports and outputs created during the run" />
          <ul className="divide-y divide-surface-border-subtle">
            {artifacts.map((a, i) => (
              <li key={a.id || i} className="px-5 py-3">
                <details className="group">
                  <summary className="flex items-center justify-between gap-3 cursor-pointer list-none">
                    <span className="flex items-center gap-2 text-sm text-zinc-200 min-w-0">
                      <ChevronRight className="w-3.5 h-3.5 text-zinc-500 transition-transform group-open:rotate-90" />
                      <span className="truncate">{a.title}</span>
                    </span>
                    <Badge mono>{a.artifact_type}</Badge>
                  </summary>
                  {a.content && (
                    <pre className="mt-3 max-h-80 overflow-auto rounded-md border border-surface-border bg-background p-4 text-xs text-zinc-300 whitespace-pre-wrap">
                      {a.content}
                    </pre>
                  )}
                </details>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {/* Trace */}
      {task.steps?.length > 0 && (
        <Card>
          <CardHeader icon={ListChecks} title="What KIRA did" description="Each step in the order it ran" />
          <ol className="divide-y divide-surface-border-subtle">
            {[...task.steps]
              .sort((a, b) => a.step_order - b.step_order)
              .map((s, i) => {
                const tool = getTool(s.tool_name);
                return (
                  <li key={s.id} className="px-5 py-3 flex items-center gap-4">
                    <span className="text-2xs font-mono text-zinc-600 w-4">{i + 1}</span>
                    <tool.icon className="w-4 h-4 text-zinc-500 flex-shrink-0" />
                    <span className="flex-1 min-w-0 text-sm text-zinc-300 truncate">{s.description}</span>
                    <span className="hidden sm:inline text-xs text-zinc-500">{tool.label}</span>
                    <span className="text-xs text-zinc-500 tabular-nums w-14 text-right">
                      {formatDuration(s.execution_time_seconds)}
                    </span>
                  </li>
                );
              })}
          </ol>
        </Card>
      )}
    </div>
  );
}
