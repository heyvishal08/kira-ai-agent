"use client";

import { useEffect, useRef } from "react";
import { ArrowLeft, Check, ChevronRight, ListChecks, RotateCcw, ShieldAlert, Terminal, X } from "lucide-react";
import { Task, TaskEvent } from "@/types";
import { cn, formatTime } from "@/lib/utils";
import { getTool } from "@/lib/catalog";
import { Badge, Button, Card, CardHeader, StatusBadge, type Tone } from "@/components/ui";

interface ExecutionViewProps {
  task: Task;
  events: TaskEvent[];
  isStreaming: boolean;
  onCancel: (taskId: string) => void;
  onApprove: (taskId: string) => void;
  onReject: (taskId: string) => void;
  onBack: () => void;
  onRetry: () => void;
}

/** Turn SCREAMING_SNAKE event types into short readable labels. */
function eventLabel(type: string): { label: string; tone: Tone } {
  const t = type.toUpperCase();
  if (t.includes("FAIL") || t.includes("ERROR")) return { label: "Error", tone: "red" };
  if (t.includes("APPROV") || t.includes("REJECT")) return { label: "Approval", tone: "amber" };
  if (t.includes("RETRY") || t.includes("RECOVER")) return { label: "Retry", tone: "amber" };
  if (t.includes("VERIF") || t.includes("CRITIC")) return { label: "Verify", tone: "purple" };
  if (t.includes("PLAN")) return { label: "Plan", tone: "indigo" };
  if (t.includes("TOOL")) return { label: "Tool", tone: "cyan" };
  if (t.includes("COMPLETE") || t.includes("FINISH")) return { label: "Done", tone: "green" };
  return {
    label: t
      .toLowerCase()
      .replace(/_/g, " ")
      .replace(/^\w/, (c) => c.toUpperCase()),
    tone: "neutral",
  };
}

export function ExecutionView({
  task,
  events,
  isStreaming,
  onCancel,
  onApprove,
  onReject,
  onBack,
  onRetry,
}: ExecutionViewProps) {
  const logRef = useRef<HTMLDivElement>(null);
  const isTerminal = ["COMPLETED", "FAILED", "CANCELLED"].includes(task.status);
  const steps = task.plan_data?.steps ?? [];
  const total = task.steps_total || steps.length;
  const done = task.status === "COMPLETED" ? total : Math.max(0, (task.current_step || 1) - 1);
  const pct = total > 0 ? Math.min(100, Math.round((done / total) * 100)) : 0;

  useEffect(() => {
    const el = logRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [events.length]);

  return (
    <div className="space-y-6 animate-fade-in">
      <button onClick={onBack} className="inline-flex items-center gap-1.5 text-sm text-zinc-500 hover:text-zinc-200">
        <ArrowLeft className="w-4 h-4" /> New task
      </button>

      {/* Header */}
      <div>
        <div className="flex flex-wrap items-center gap-2.5">
          <StatusBadge status={task.status} />
          {total > 0 && !isTerminal && (
            <span className="text-xs text-zinc-500">
              Step {Math.min(task.current_step || 1, total)} of {total}
            </span>
          )}
          {isStreaming && <span className="text-xs text-zinc-500">· Live</span>}
        </div>
        <div className="mt-3 flex flex-col md:flex-row md:items-start justify-between gap-4">
          <h1 className="text-xl sm:text-2xl font-semibold tracking-tight text-white leading-snug max-w-3xl">
            {task.goal}
          </h1>
          <div className="flex gap-2 flex-shrink-0">
            {!isTerminal && (
              <Button variant="danger" size="sm" icon={X} onClick={() => onCancel(task.id)}>
                Cancel
              </Button>
            )}
            {(task.status === "FAILED" || task.status === "CANCELLED") && (
              <Button variant="primary" size="sm" icon={RotateCcw} onClick={onRetry}>
                Run again
              </Button>
            )}
          </div>
        </div>

        {/* Progress */}
        {total > 0 && (
          <div className="mt-5 h-1 w-full rounded-full bg-surface-200 overflow-hidden">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-500",
                task.status === "FAILED" ? "bg-rose-500" : "bg-indigo-500"
              )}
              style={{ width: `${pct}%` }}
            />
          </div>
        )}
      </div>

      {/* Approval */}
      {task.status === "WAITING_FOR_APPROVAL" && (
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/[0.07] p-5">
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h2 className="text-sm font-semibold text-amber-100">Your approval is needed</h2>
              <p className="mt-1 text-sm text-zinc-300">
                The next step would act outside the sandbox (for example, sending an email). KIRA has paused until you
                decide.
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <Button variant="success" size="sm" icon={Check} onClick={() => onApprove(task.id)}>
                  Approve and continue
                </Button>
                <Button variant="danger" size="sm" icon={X} onClick={() => onReject(task.id)}>
                  Reject
                </Button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Failure */}
      {task.status === "FAILED" && task.error_summary && (
        <div className="rounded-xl border border-rose-500/25 bg-rose-500/[0.07] p-5">
          <h2 className="text-sm font-semibold text-rose-200">What went wrong</h2>
          <p className="mt-1 text-sm text-zinc-300 whitespace-pre-wrap">{task.error_summary}</p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Plan */}
        <Card className="lg:col-span-2 self-start">
          <CardHeader
            icon={ListChecks}
            title="Plan"
            description={steps.length ? `${steps.length} steps` : "Building a plan…"}
          />
          {steps.length > 0 ? (
            <ol className="p-5">
              {steps.map((s, idx) => {
                const n = s.id || idx + 1;
                const completed = task.status === "COMPLETED" || n < task.current_step;
                const running = !isTerminal && n === task.current_step;
                const failed = task.status === "FAILED" && n === task.current_step;
                const tool = getTool(s.tool);
                const last = idx === steps.length - 1;
                return (
                  <li key={n} className="relative flex gap-3 pb-5 last:pb-0">
                    {!last && (
                      <span
                        className={cn(
                          "absolute left-[11px] top-7 bottom-1 w-px",
                          completed ? "bg-indigo-500/50" : "bg-surface-300"
                        )}
                      />
                    )}
                    <span
                      className={cn(
                        "relative z-10 w-6 h-6 rounded-full flex items-center justify-center text-2xs font-medium flex-shrink-0 border",
                        failed
                          ? "bg-rose-500/15 border-rose-500/40 text-rose-300"
                          : completed
                          ? "bg-indigo-500 border-indigo-500 text-white"
                          : running
                          ? "bg-surface-100 border-indigo-400 text-indigo-300"
                          : "bg-surface-100 border-surface-300 text-zinc-500"
                      )}
                    >
                      {failed ? <X className="w-3 h-3" /> : completed ? <Check className="w-3 h-3" /> : n}
                      {running && <span className="absolute inset-0 rounded-full border border-indigo-400 animate-ping" />}
                    </span>
                    <div className="min-w-0 pt-0.5">
                      <p className={cn("text-sm leading-snug", completed || running ? "text-zinc-100" : "text-zinc-500")}>
                        {s.description}
                      </p>
                      <span className="mt-1.5 inline-flex items-center gap-1 text-2xs text-zinc-500">
                        <tool.icon className="w-3 h-3" /> {tool.label}
                      </span>
                    </div>
                  </li>
                );
              })}
            </ol>
          ) : (
            <div className="p-5 space-y-3">
              {[0, 1, 2].map((i) => (
                <div key={i} className="flex gap-3">
                  <div className="w-6 h-6 rounded-full bg-surface-200 animate-pulse" />
                  <div className="flex-1 h-4 mt-1 rounded bg-surface-200 animate-pulse" />
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Activity log */}
        <Card className="lg:col-span-3 flex flex-col lg:h-[560px] h-[440px]">
          <CardHeader
            icon={Terminal}
            title="Activity"
            description="Every decision and tool call, as it happens"
            action={<span className="text-xs text-zinc-500 tabular-nums">{events.length} events</span>}
          />
          <div ref={logRef} className="flex-1 overflow-y-auto">
            {events.length === 0 ? (
              <div className="p-5 text-sm text-zinc-500">Waiting for the first event…</div>
            ) : (
              <ul className="divide-y divide-surface-border-subtle">
                {events.map((ev, i) => {
                  const meta = eventLabel(ev.event_type);
                  const hasPayload = ev.payload && Object.keys(ev.payload).length > 0;
                  const latest = i === events.length - 1 && isStreaming;
                  return (
                    <li key={ev.id || i} className={cn("px-5 py-3", latest && "bg-indigo-500/[0.05]")}>
                      <div className="flex items-start gap-3">
                        <span className="text-2xs font-mono text-zinc-600 pt-0.5 w-14 flex-shrink-0 tabular-nums">
                          {formatTime(ev.timestamp)}
                        </span>
                        <Badge tone={meta.tone} className="flex-shrink-0 w-[60px] justify-center">
                          {meta.label}
                        </Badge>
                        <div className="min-w-0 flex-1">
                          <p className="text-sm text-zinc-200 leading-snug break-words">{ev.summary}</p>
                          {hasPayload && (
                            <details className="group mt-1">
                              <summary className="inline-flex items-center gap-1 text-2xs text-zinc-500 hover:text-zinc-300 cursor-pointer list-none">
                                <ChevronRight className="w-3 h-3 transition-transform group-open:rotate-90" />
                                Details
                              </summary>
                              <pre className="mt-2 max-h-48 overflow-auto rounded-md bg-background border border-surface-border p-3 text-2xs font-mono text-zinc-400 whitespace-pre-wrap break-all">
                                {JSON.stringify(ev.payload, null, 2)}
                              </pre>
                            </details>
                          )}
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
