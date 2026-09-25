"use client";

import { useEffect, useState } from "react";
import { 
  Activity, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  Layers, 
  FileText, 
  Wrench, 
  TrendingUp,
  ArrowRight,
  ShieldCheck
} from "lucide-react";
import { Task } from "@/types";
import { formatDate } from "@/lib/utils";

interface DashboardViewProps {
  onSelectTask: (taskId: string) => void;
  onNewTask: () => void;
}

export function DashboardView({ onSelectTask, onNewTask }: DashboardViewProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [docCount, setDocCount] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [tasksRes, docsRes] = await Promise.all([
          fetch("/api/tasks"),
          fetch("/api/documents"),
        ]);
        if (tasksRes.ok) {
          const tasksData = await tasksRes.json();
          setTasks(tasksData);
        }
        if (docsRes.ok) {
          const docsData = await docsRes.json();
          setDocCount(docsData.length);
        }
      } catch (err) {
        console.error("Dashboard data load error", err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const totalTasks = tasks.length;
  const completedTasks = tasks.filter((t) => t.status === "COMPLETED").length;
  const failedTasks = tasks.filter((t) => t.status === "FAILED").length;
  const successRate = totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 100;

  return (
    <div className="max-w-6xl mx-auto w-full py-3 sm:py-6 space-y-5 sm:space-y-8">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">System Telemetry & Analytics</h2>
          <p className="text-zinc-400 text-xs mt-1">
            Real metrics computed from active PostgreSQL / SQLite state machine events.
          </p>
        </div>
        <button
          onClick={onNewTask}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium shadow-md shadow-indigo-600/20 transition self-start"
        >
          <span>Launch New Task</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Total Tasks */}
        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Total Tasks</span>
            <Activity className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="text-2xl font-bold text-white mb-1">{loading ? "..." : totalTasks}</div>
          <div className="text-[11px] text-zinc-400">Orchestrated workflows</div>
        </div>

        {/* Success Rate */}
        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Success Rate</span>
            <TrendingUp className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-emerald-400 mb-1">{loading ? "..." : `${successRate}%`}</div>
          <div className="text-[11px] text-zinc-400">{completedTasks} succeeded, {failedTasks} failed</div>
        </div>

        {/* Knowledge Documents */}
        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">RAG Documents</span>
            <FileText className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white mb-1">{loading ? "..." : docCount}</div>
          <div className="text-[11px] text-zinc-400">Indexed for semantic search</div>
        </div>

        {/* Available Tools */}
        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Active Tools</span>
            <Wrench className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold text-purple-400 mb-1">7 Tools</div>
          <div className="text-[11px] text-zinc-400">Sandboxed & permission-gated</div>
        </div>
      </div>

      {/* Recent Tasks List */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-surface-border">
          <h3 className="text-sm font-semibold text-white">Recent Task Executions</h3>
          <span className="text-xs font-mono text-zinc-400">{tasks.length} total</span>
        </div>

        {tasks.length > 0 ? (
          <div className="divide-y divide-surface-border/60">
            {tasks.slice(0, 8).map((t) => (
              <div
                key={t.id}
                onClick={() => onSelectTask(t.id)}
                className="py-3 px-2 flex items-center justify-between gap-4 hover:bg-surface-100/50 rounded-xl transition cursor-pointer group"
              >
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-medium text-zinc-200 group-hover:text-indigo-300 transition truncate">
                    {t.goal}
                  </p>
                  <span className="text-[10px] font-mono text-zinc-500">
                    {formatDate(t.created_at)} • ID: {t.id.slice(0, 8)}
                  </span>
                </div>

                <div className="flex items-center gap-3">
                  <span
                    className={`text-[10px] font-mono px-2 py-0.5 rounded-full border ${
                      t.status === "COMPLETED"
                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                        : t.status === "EXECUTING"
                        ? "bg-cyan-500/10 text-cyan-400 border-cyan-500/20 animate-pulse"
                        : t.status === "FAILED"
                        ? "bg-rose-500/10 text-rose-400 border-rose-500/20"
                        : "bg-surface-200 text-zinc-300 border-surface-border"
                    }`}
                  >
                    {t.status}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5 text-zinc-500 group-hover:text-zinc-300 transition" />
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-8 text-center text-xs text-zinc-500">
            No tasks executed yet. Launch a new task to view live execution logs.
          </div>
        )}
      </div>
    </div>
  );
}
