"use client";

import { useEffect, useState } from "react";
import { ListTodo, ArrowRight, CheckCircle2, XCircle, Clock } from "lucide-react";
import { Task } from "@/types";
import { formatDate } from "@/lib/utils";

interface TasksListViewProps {
  onSelectTask: (taskId: string) => void;
}

export function TasksListView({ onSelectTask }: TasksListViewProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchTasks() {
      try {
        const res = await fetch("/api/tasks");
        if (res.ok) {
          const data = await res.json();
          setTasks(data);
        }
      } catch (err) {
        console.error("Failed to load tasks", err);
      } finally {
        setLoading(false);
      }
    }
    fetchTasks();
  }, []);

  return (
    <div className="max-w-6xl mx-auto w-full py-3 sm:py-6 space-y-4 sm:space-y-6">
      <div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">Execution History & Audit Log</h2>
        <p className="text-zinc-400 text-xs mt-1">
          Complete chronological record of all user goals, decomposed plans, executed tool calls, and verified deliveries.
        </p>
      </div>

      <div className="glass-panel p-4 sm:p-6 rounded-2xl space-y-4">
        {tasks.length > 0 ? (
          <div className="divide-y divide-surface-border/60">
            {tasks.map((task) => (
              <div
                key={task.id}
                onClick={() => onSelectTask(task.id)}
                className="py-4 px-3 flex items-center justify-between gap-4 hover:bg-surface-100/50 rounded-xl transition cursor-pointer group"
              >
                <div className="min-w-0 flex-1">
                  <h4 className="text-sm font-medium text-zinc-100 group-hover:text-indigo-300 transition line-clamp-1 mb-1">
                    {task.goal}
                  </h4>
                  <div className="flex items-center gap-3 text-[11px] font-mono text-zinc-500">
                    <span>ID: {task.id.slice(0, 8)}</span>
                    <span>•</span>
                    <span>{formatDate(task.created_at)}</span>
                    <span>•</span>
                    <span>{task.steps_total || 1} steps</span>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span
                    className={`text-[10px] font-mono px-2.5 py-0.5 rounded-full border ${
                      task.status === "COMPLETED"
                        ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/20"
                        : task.status === "EXECUTING"
                        ? "bg-cyan-500/10 text-cyan-400 border-cyan-500/20 animate-pulse"
                        : task.status === "FAILED"
                        ? "bg-rose-500/10 text-rose-400 border-rose-500/20"
                        : "bg-surface-200 text-zinc-300 border-surface-border"
                    }`}
                  >
                    {task.status}
                  </span>
                  <ArrowRight className="w-4 h-4 text-zinc-500 group-hover:text-zinc-200 transition" />
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-12 text-center text-xs text-zinc-500 font-mono">
            {loading ? "Loading task history..." : "No recorded tasks in database."}
          </div>
        )}
      </div>
    </div>
  );
}
