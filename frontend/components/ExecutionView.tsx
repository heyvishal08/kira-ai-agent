"use client";

import { 
  CheckCircle2, 
  CircleDot, 
  Circle, 
  Activity, 
  ShieldAlert, 
  RotateCcw, 
  XCircle, 
  Clock, 
  Terminal, 
  Layers, 
  Check, 
  X,
  FileCheck,
  Sparkles
} from "lucide-react";
import { Task, TaskEvent, TaskStatus } from "@/types";
import { cn, formatDate, formatDuration } from "@/lib/utils";

interface ExecutionViewProps {
  task: Task;
  events: TaskEvent[];
  isStreaming: boolean;
  onCancel: (taskId: string) => void;
  onApprove: (taskId: string) => void;
  onReject: (taskId: string) => void;
}

export function ExecutionView({
  task,
  events,
  isStreaming,
  onCancel,
  onApprove,
  onReject,
}: ExecutionViewProps) {
  const getStatusBadge = (status: TaskStatus) => {
    switch (status) {
      case "COMPLETED":
        return {
          bg: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
          icon: CheckCircle2,
          label: "Completed",
        };
      case "EXECUTING":
        return {
          bg: "bg-cyan-500/10 text-cyan-400 border-cyan-500/30 animate-pulse",
          icon: CircleDot,
          label: "Executing",
        };
      case "PLANNING":
        return {
          bg: "bg-indigo-500/10 text-indigo-400 border-indigo-500/30",
          icon: Layers,
          label: "Planning",
        };
      case "VERIFYING":
        return {
          bg: "bg-purple-500/10 text-purple-400 border-purple-500/30 animate-pulse",
          icon: FileCheck,
          label: "Verifying",
        };
      case "WAITING_FOR_APPROVAL":
        return {
          bg: "bg-amber-500/10 text-amber-400 border-amber-500/30 animate-pulse",
          icon: ShieldAlert,
          label: "Approval Required",
        };
      case "RETRYING":
        return {
          bg: "bg-amber-500/10 text-amber-400 border-amber-500/30",
          icon: RotateCcw,
          label: "Retrying",
        };
      case "FAILED":
        return {
          bg: "bg-rose-500/10 text-rose-400 border-rose-500/30",
          icon: XCircle,
          label: "Failed",
        };
      case "CANCELLED":
        return {
          bg: "bg-zinc-500/10 text-zinc-400 border-zinc-500/30",
          icon: XCircle,
          label: "Cancelled",
        };
      default:
        return {
          bg: "bg-zinc-500/10 text-zinc-400 border-zinc-500/30",
          icon: Clock,
          label: "Pending",
        };
    }
  };

  const badge = getStatusBadge(task.status);
  const StatusIcon = badge.icon;
  const isTerminal = ["COMPLETED", "FAILED", "CANCELLED"].includes(task.status);

  return (
    <div className="max-w-5xl mx-auto w-full py-3 sm:py-6 space-y-4 sm:space-y-6">
      {/* Top Banner: Goal & State */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl glow-border">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
          <div className="flex items-center gap-2.5">
            <div className={cn("px-3 py-1 rounded-full border text-xs font-mono flex items-center gap-1.5", badge.bg)}>
              <StatusIcon className="w-3.5 h-3.5" />
              <span>{badge.label.toUpperCase()}</span>
            </div>
            {task.steps_total > 0 && (
              <span className="text-xs font-mono text-zinc-400">
                Step {task.current_step} of {task.steps_total}
              </span>
            )}
          </div>

          {!isTerminal && (
            <button
              onClick={() => onCancel(task.id)}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-surface-100 hover:bg-rose-500/20 text-zinc-400 hover:text-rose-300 text-xs transition border border-surface-border"
            >
              <X className="w-3.5 h-3.5" />
              <span>Cancel Task</span>
            </button>
          )}
        </div>

        <h3 className="text-lg md:text-xl font-semibold text-white mb-2 leading-relaxed">
          {task.goal}
        </h3>

        <div className="flex flex-wrap items-center gap-2 sm:gap-4 text-xs font-mono text-zinc-400 pt-3 border-t border-surface-border">
          <span>ID: {task.id.slice(0, 8)}</span>
          <span>Created: {formatDate(task.created_at)}</span>
          {isStreaming && (
            <span className="flex items-center gap-1.5 text-cyan-400">
              <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
              <span>LIVE SSE STREAM</span>
            </span>
          )}
        </div>
      </div>

      {/* Human Approval Required Card */}
      {task.status === "WAITING_FOR_APPROVAL" && (
        <div className="p-3 sm:p-5 rounded-2xl bg-amber-500/10 border border-amber-500/30 space-y-3">
          <div className="flex items-center gap-2 text-amber-400 font-semibold text-sm">
            <ShieldAlert className="w-5 h-5 flex-shrink-0" />
            <span>Human Approval Required</span>
          </div>
          <p className="text-xs text-zinc-300 leading-relaxed">
            KIRA has halted execution before proceeding with a protected external or persistent action.
            Review the step parameters and choose whether to authorize execution.
          </p>
          <div className="flex items-center gap-3 pt-2">
            <button
              onClick={() => onApprove(task.id)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium shadow-md shadow-emerald-600/20 transition"
            >
              <Check className="w-4 h-4" />
              <span>Approve & Continue</span>
            </button>
            <button
              onClick={() => onReject(task.id)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-surface-100 hover:bg-rose-500/20 text-zinc-300 hover:text-rose-300 text-xs font-medium border border-surface-border transition"
            >
              <X className="w-4 h-4" />
              <span>Reject Action</span>
            </button>
          </div>
        </div>
      )}

      {/* Two Column Layout: Plan Checklist vs Event Timeline */}
      <div className="grid grid-cols-1 gap-4 sm:gap-6 lg:grid-cols-12">
        {/* Left Column: Structured Plan Checklist (5 cols) */}
        <div className="lg:col-span-5 glass-panel p-3 sm:p-5 rounded-2xl space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-surface-border">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Layers className="w-4 h-4 text-indigo-400" />
              <span>Execution Plan</span>
            </div>
            {task.plan_data && (
              <span className="text-[11px] font-mono text-zinc-400 uppercase">
                {task.plan_data.complexity}
              </span>
            )}
          </div>

          {task.plan_data?.steps && task.plan_data.steps.length > 0 ? (
            <div className="space-y-3">
              {task.plan_data.steps.map((s, idx) => {
                const stepNum = s.id || idx + 1;
                const isCompleted = task.status === "COMPLETED" || stepNum < task.current_step;
                const isRunning = task.status === "EXECUTING" && stepNum === task.current_step;
                const isPending = stepNum > task.current_step;

                return (
                  <div
                    key={stepNum}
                    className={cn(
                      "p-3 rounded-xl border text-xs transition-all",
                      isRunning
                        ? "bg-cyan-500/10 border-cyan-500/30 text-white shadow-sm"
                        : isCompleted
                        ? "bg-surface-100/60 border-surface-border text-zinc-300"
                        : "bg-surface-100/30 border-surface-border/50 text-zinc-500"
                    )}
                  >
                    <div className="flex items-start gap-2.5">
                      <div className="mt-0.5">
                        {isCompleted ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                        ) : isRunning ? (
                          <CircleDot className="w-4 h-4 text-cyan-400 animate-pulse" />
                        ) : (
                          <Circle className="w-4 h-4 text-zinc-600" />
                        )}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between gap-2 mb-1">
                          <span className="font-mono text-[10px] uppercase tracking-wider text-zinc-400">
                            Step {stepNum}
                          </span>
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-surface-200 text-indigo-300">
                            {s.tool}
                          </span>
                        </div>
                        <p className="text-xs leading-relaxed">{s.description}</p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="py-8 text-center text-xs text-zinc-500 font-mono">
              Synthesizing structured plan...
            </div>
          )}
        </div>

        {/* Right Column: Execution Event Timeline (7 cols) */}
        <div className="lg:col-span-7 glass-panel p-3 sm:p-5 rounded-2xl flex flex-col h-[360px] sm:h-[420px] lg:h-[520px]">
          <div className="flex items-center justify-between pb-3 border-b border-surface-border mb-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-white">
              <Terminal className="w-4 h-4 text-cyan-400" />
              <span>Real-Time Event Stream</span>
            </div>
            <span className="text-[11px] font-mono text-zinc-400">
              {events.length} Events Logged
            </span>
          </div>

          {/* Scrollable Events List */}
          <div className="flex-1 overflow-y-auto pr-1 space-y-2.5 font-mono text-xs">
            {events.map((ev, index) => {
              const isLast = index === events.length - 1;
              return (
                <div
                  key={ev.id || index}
                  className={cn(
                    "p-3 rounded-xl border transition-all",
                    isLast && isStreaming
                      ? "bg-indigo-950/30 border-indigo-500/40 text-indigo-200"
                      : "bg-surface-100/50 border-surface-border text-zinc-300"
                  )}
                >
                  <div className="flex items-center justify-between gap-2 text-[10px] text-zinc-500 mb-1">
                    <span className="text-indigo-400 font-semibold">{ev.event_type}</span>
                    <span>{formatDate(ev.timestamp)}</span>
                  </div>
                  <p className="text-xs leading-relaxed text-zinc-200">{ev.summary}</p>
                  {ev.payload && Object.keys(ev.payload).length > 0 && (
                    <div className="mt-1.5 pt-1.5 border-t border-surface-border/60 text-[11px] text-zinc-400 truncate">
                      {JSON.stringify(ev.payload)}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
