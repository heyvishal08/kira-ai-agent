"use client";

import { useEffect, useMemo, useState } from "react";
import { Inbox, Plus, Search } from "lucide-react";
import { Task } from "@/types";
import { cn } from "@/lib/utils";
import { Button, Card, EmptyState, PageHeader } from "@/components/ui";
import { TaskRow, TaskRowSkeleton } from "@/components/TaskRow";

interface TasksListViewProps {
  onSelectTask: (taskId: string) => void;
  onNewTask: () => void;
}

const FILTERS = [
  { id: "all", label: "All" },
  { id: "completed", label: "Completed" },
  { id: "active", label: "In progress" },
  { id: "failed", label: "Failed" },
] as const;

type FilterId = (typeof FILTERS)[number]["id"];

function matches(task: Task, f: FilterId) {
  if (f === "all") return true;
  if (f === "completed") return task.status === "COMPLETED";
  if (f === "failed") return task.status === "FAILED" || task.status === "CANCELLED";
  return !["COMPLETED", "FAILED", "CANCELLED"].includes(task.status);
}

export function TasksListView({ onSelectTask, onNewTask }: TasksListViewProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<FilterId>("all");
  const [query, setQuery] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const res = await fetch("/api/tasks");
        if (res.ok) setTasks(await res.json());
      } catch (err) {
        console.error("Failed to load tasks", err);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const visible = useMemo(
    () =>
      tasks.filter((t) => matches(t, filter) && (!query || t.goal.toLowerCase().includes(query.toLowerCase()))),
    [tasks, filter, query]
  );

  return (
    <div className="space-y-6 animate-fade-in">
      <PageHeader
        title="History"
        description="Every task KIRA has run, with its plan, tool calls and verified answer."
        actions={
          <Button variant="primary" icon={Plus} onClick={onNewTask}>
            New task
          </Button>
        }
      />

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="inline-flex rounded-lg border border-surface-border bg-surface-50 p-0.5 self-start">
          {FILTERS.map((f) => {
            const count = tasks.filter((t) => matches(t, f.id)).length;
            return (
              <button
                key={f.id}
                onClick={() => setFilter(f.id)}
                className={cn(
                  "h-7 px-3 rounded-md text-xs transition-colors",
                  filter === f.id ? "bg-surface-200 text-white" : "text-zinc-400 hover:text-zinc-200"
                )}
              >
                {f.label}
                <span className="ml-1.5 text-zinc-500 tabular-nums">{count}</span>
              </button>
            );
          })}
        </div>
        <div className="relative sm:w-72">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-500" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search tasks"
            className="w-full h-9 rounded-lg border border-surface-border bg-surface-50 pl-9 pr-3 text-sm text-zinc-200 placeholder:text-zinc-500 focus:outline-none focus:border-indigo-500/50"
          />
        </div>
      </div>

      <Card>
        {loading ? (
          <TaskRowSkeleton rows={6} />
        ) : visible.length > 0 ? (
          <ul className="divide-y divide-surface-border-subtle">
            {visible.map((t) => (
              <TaskRow key={t.id} task={t} onClick={() => onSelectTask(t.id)} />
            ))}
          </ul>
        ) : (
          <EmptyState
            icon={Inbox}
            title={tasks.length === 0 ? "No tasks yet" : "No matching tasks"}
            description={
              tasks.length === 0 ? "Tasks you run will show up here." : "Try a different filter or search term."
            }
          />
        )}
      </Card>
    </div>
  );
}
