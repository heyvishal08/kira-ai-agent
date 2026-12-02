"use client";

import { useEffect, useState } from "react";
import { Activity, CheckCircle2, FileText, Inbox, Plus, Wrench } from "lucide-react";
import { Task } from "@/types";
import { Button, Card, CardHeader, EmptyState, PageHeader, Stat } from "@/components/ui";
import { TaskRow, TaskRowSkeleton } from "@/components/TaskRow";

interface DashboardViewProps {
  onSelectTask: (taskId: string) => void;
  onNewTask: () => void;
}

export function DashboardView({ onSelectTask, onNewTask }: DashboardViewProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [docCount, setDocCount] = useState(0);
  const [toolCount, setToolCount] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [t, d, tl] = await Promise.all([fetch("/api/tasks"), fetch("/api/documents"), fetch("/api/tools")]);
        if (t.ok) setTasks(await t.json());
        if (d.ok) setDocCount((await d.json()).length);
        if (tl.ok) setToolCount((await tl.json()).length);
      } catch (err) {
        console.error("Dashboard load error", err);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const total = tasks.length;
  const completed = tasks.filter((t) => t.status === "COMPLETED").length;
  const failed = tasks.filter((t) => t.status === "FAILED").length;
  const finished = completed + failed;
  const successRate = finished > 0 ? Math.round((completed / finished) * 100) : null;

  const breakdown = [
    { label: "Completed", count: completed, color: "bg-emerald-400" },
    { label: "Failed", count: failed, color: "bg-rose-400" },
    { label: "Cancelled", count: tasks.filter((t) => t.status === "CANCELLED").length, color: "bg-zinc-500" },
    {
      label: "In progress",
      count: tasks.filter((t) => !["COMPLETED", "FAILED", "CANCELLED"].includes(t.status)).length,
      color: "bg-cyan-400",
    },
  ];

  return (
    <div className="space-y-8 animate-fade-in">
      <PageHeader
        title="Overview"
        description="How KIRA has been used so far, computed live from the task database."
        actions={
          <Button variant="primary" icon={Plus} onClick={onNewTask}>
            New task
          </Button>
        }
      />

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Stat label="Tasks run" value={total} icon={Activity} loading={loading} hint="All time" />
        <Stat
          label="Success rate"
          value={successRate === null ? "—" : `${successRate}%`}
          icon={CheckCircle2}
          loading={loading}
          hint={`${completed} completed · ${failed} failed`}
        />
        <Stat label="Documents" value={docCount} icon={FileText} loading={loading} hint="Indexed for search" />
        <Stat label="Tools" value={toolCount} icon={Wrench} loading={loading} hint="Sandboxed & available" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardHeader title="Recent tasks" description="Click a task to see its answer and trace" />
          {loading ? (
            <TaskRowSkeleton />
          ) : tasks.length > 0 ? (
            <ul className="divide-y divide-surface-border-subtle">
              {tasks.slice(0, 6).map((t) => (
                <TaskRow key={t.id} task={t} onClick={() => onSelectTask(t.id)} />
              ))}
            </ul>
          ) : (
            <EmptyState
              icon={Inbox}
              title="No tasks yet"
              description="Run your first task or try one of the examples."
              action={
                <Button variant="primary" size="sm" icon={Plus} onClick={onNewTask}>
                  New task
                </Button>
              }
            />
          )}
        </Card>

        <Card className="self-start">
          <CardHeader title="Outcomes" description="Final status of every task" />
          <div className="p-5">
            <div className="flex h-2 rounded-full overflow-hidden bg-surface-200">
              {total > 0 &&
                breakdown.map((b) =>
                  b.count > 0 ? (
                    <div key={b.label} className={b.color} style={{ width: `${(b.count / total) * 100}%` }} />
                  ) : null
                )}
            </div>
            <ul className="mt-5 space-y-3">
              {breakdown.map((b) => (
                <li key={b.label} className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2 text-zinc-300">
                    <span className={`w-2 h-2 rounded-full ${b.color}`} />
                    {b.label}
                  </span>
                  <span className="text-zinc-500 tabular-nums">{loading ? "…" : b.count}</span>
                </li>
              ))}
            </ul>
          </div>
        </Card>
      </div>
    </div>
  );
}
