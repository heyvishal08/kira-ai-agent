"use client";

import { ChevronRight } from "lucide-react";
import { Task } from "@/types";
import { formatRelative } from "@/lib/utils";
import { getTool } from "@/lib/catalog";
import { Skeleton, StatusBadge } from "@/components/ui";

export function TaskRow({ task, onClick }: { task: Task; onClick: () => void }) {
  const tools = Array.from(new Set((task.plan_data?.steps ?? []).map((s) => s.tool))).slice(0, 3);
  return (
    <li>
      <button
        onClick={onClick}
        className="group w-full text-left flex items-center gap-4 px-5 py-3.5 hover:bg-surface-100 transition-colors"
      >
        <div className="min-w-0 flex-1">
          <p className="text-sm text-zinc-100 truncate group-hover:text-white">{task.goal}</p>
          <div className="mt-1 flex items-center gap-2 text-xs text-zinc-500">
            <span>{formatRelative(task.created_at)}</span>
            {tools.length === 0 && task.steps_total > 0 && (
              <>
                <span className="text-zinc-700">·</span>
                <span>
                  {task.steps_total} step{task.steps_total === 1 ? "" : "s"}
                </span>
              </>
            )}
            {tools.length > 0 && (
              <>
                <span className="text-zinc-700">·</span>
                <span className="flex items-center gap-2 truncate">
                  {tools.map((id) => {
                    const t = getTool(id);
                    return (
                      <span key={id} className="inline-flex items-center gap-1">
                        <t.icon className="w-3 h-3" />
                        {t.short}
                      </span>
                    );
                  })}
                </span>
              </>
            )}
          </div>
        </div>
        <StatusBadge status={task.status} />
        <ChevronRight className="w-4 h-4 text-zinc-600 group-hover:text-zinc-300 transition-colors flex-shrink-0" />
      </button>
    </li>
  );
}

export function TaskRowSkeleton({ rows = 4 }: { rows?: number }) {
  return (
    <ul className="divide-y divide-surface-border-subtle">
      {Array.from({ length: rows }).map((_, i) => (
        <li key={i} className="px-5 py-4 flex items-center gap-4">
          <div className="flex-1 space-y-2">
            <Skeleton className="h-4 w-3/4" />
            <Skeleton className="h-3 w-1/4" />
          </div>
          <Skeleton className="h-5 w-20" />
        </li>
      ))}
    </ul>
  );
}
