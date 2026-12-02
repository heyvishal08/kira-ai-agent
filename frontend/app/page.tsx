"use client";

import { useEffect, useState } from "react";
import { Loader2, XCircle } from "lucide-react";
import { Sidebar, type TabId } from "@/components/Sidebar";
import { TaskComposer } from "@/components/TaskComposer";
import { ExecutionView } from "@/components/ExecutionView";
import { ResultView } from "@/components/ResultView";
import { DashboardView } from "@/components/DashboardView";
import { KnowledgeView } from "@/components/KnowledgeView";
import { ToolsView } from "@/components/ToolsView";
import { TasksListView } from "@/components/TasksListView";
import { EvaluationsView } from "@/components/EvaluationsView";
import { ArchitectureTourModal } from "@/components/ArchitectureTourModal";
import { Button } from "@/components/ui";
import { useTaskStream } from "@/hooks/useTaskStream";

export default function App() {
  const [activeTab, setActiveTab] = useState<TabId>("composer");
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const [isTourOpen, setIsTourOpen] = useState(false);
  const [launchError, setLaunchError] = useState<string | null>(null);
  const [launchingGoal, setLaunchingGoal] = useState<{ prompt: string; tools: string[] } | null>(null);

  const { task, events, isStreaming, refetch } = useTaskStream(activeTaskId);

  useEffect(() => {
    async function fetchHealth() {
      try {
        const res = await fetch("/api/health");
        if (res.ok) setSystemHealth(await res.json());
      } catch (err) {
        console.error("Health check error", err);
      }
    }
    fetchHealth();
    const interval = setInterval(fetchHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  // Scroll to top whenever the view changes
  useEffect(() => {
    document.getElementById("main-scroll")?.scrollTo({ top: 0 });
  }, [activeTab, activeTaskId]);

  const openTask = (taskId: string) => {
    setLaunchError(null);
    setActiveTaskId(taskId);
    setActiveTab("execution");
  };

  const goNewTask = () => {
    setActiveTaskId(null);
    setLaunchError(null);
    setActiveTab("composer");
  };

  const runTask = async (prompt: string, tools: string[], requireApproval = false) => {
    setLaunchError(null);
    setLaunchingGoal({ prompt, tools });
    setActiveTaskId(null);
    setActiveTab("execution");
    try {
      const res = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          goal: prompt.trim(),
          preferred_tools: tools.length > 0 ? tools : undefined,
          require_approval: requireApproval,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setActiveTaskId(data.id);
      } else {
        const err = await res.json().catch(() => ({}));
        setLaunchError(err.detail || err.message || `The server returned an error (${res.status}).`);
      }
    } catch (err: any) {
      setLaunchError(err.message || "Could not reach the KIRA backend.");
    }
  };

  const post = async (url: string, body?: object) => {
    try {
      await fetch(url, {
        method: "POST",
        headers: body ? { "Content-Type": "application/json" } : undefined,
        body: body ? JSON.stringify(body) : undefined,
      });
      await refetch();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="flex min-h-screen lg:h-screen bg-background">
      <Sidebar
        activeTab={activeTab}
        setActiveTab={(tab) => (tab === "composer" ? goNewTask() : setActiveTab(tab))}
        onOpenTour={() => setIsTourOpen(true)}
        health={systemHealth}
      />

      <main id="main-scroll" className="flex-1 min-w-0 lg:overflow-y-auto pt-14 lg:pt-0">
        <div className="mx-auto w-full max-w-6xl px-4 sm:px-6 lg:px-10 py-6 sm:py-10">
          {activeTab === "composer" && (
            <TaskComposer onRun={runTask} onOpenTour={() => setIsTourOpen(true)} />
          )}

          {activeTab === "execution" &&
            (launchError ? (
              <div className="max-w-md mx-auto py-20 text-center animate-fade-in">
                <div className="w-11 h-11 rounded-full bg-rose-500/10 border border-rose-500/25 text-rose-400 flex items-center justify-center mx-auto">
                  <XCircle className="w-5 h-5" />
                </div>
                <h2 className="mt-4 text-lg font-semibold text-white">Couldn’t start the task</h2>
                <p className="mt-2 text-sm text-zinc-400">{launchError}</p>
                <div className="mt-6 flex items-center justify-center gap-2">
                  {launchingGoal && (
                    <Button variant="primary" onClick={() => runTask(launchingGoal.prompt, launchingGoal.tools)}>
                      Try again
                    </Button>
                  )}
                  <Button onClick={goNewTask}>Back</Button>
                </div>
              </div>
            ) : !task ? (
              <div className="max-w-md mx-auto py-24 text-center animate-fade-in">
                <Loader2 className="w-6 h-6 text-indigo-400 animate-spin mx-auto" />
                <h2 className="mt-4 text-base font-medium text-white">Starting the agent…</h2>
                <p className="mt-1.5 text-sm text-zinc-500">Reading your goal and building a plan.</p>
                {launchingGoal && (
                  <p className="mt-4 text-sm text-zinc-400 italic line-clamp-2">“{launchingGoal.prompt}”</p>
                )}
              </div>
            ) : task.status === "COMPLETED" ? (
              <ResultView task={task} onBack={goNewTask} onRerun={() => runTask(task.goal, [])} />
            ) : (
              <ExecutionView
                task={task}
                events={events}
                isStreaming={isStreaming}
                onCancel={(id) => post(`/api/tasks/${id}/cancel`)}
                onApprove={(id) => post(`/api/tasks/${id}/approve`)}
                onReject={(id) =>
                  post(`/api/tasks/${id}/reject`, { approved: false, rejection_reason: "Rejected by user in UI" })
                }
                onBack={goNewTask}
                onRetry={() => runTask(task.goal, [])}
              />
            ))}

          {activeTab === "dashboard" && <DashboardView onSelectTask={openTask} onNewTask={goNewTask} />}
          {activeTab === "tasks" && <TasksListView onSelectTask={openTask} onNewTask={goNewTask} />}
          {activeTab === "knowledge" && <KnowledgeView />}
          {activeTab === "tools" && <ToolsView />}
          {activeTab === "evaluations" && <EvaluationsView onRunScenario={(p, t) => runTask(p, t)} />}
        </div>
      </main>

      <ArchitectureTourModal
        isOpen={isTourOpen}
        onClose={() => setIsTourOpen(false)}
        onLaunchDemo={(p, t) => {
          setIsTourOpen(false);
          runTask(p, t);
        }}
      />
    </div>
  );
}
