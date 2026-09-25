"use client";

import { useEffect, useState } from "react";
import { 
  Bot, 
  Activity, 
  Database, 
  Cpu, 
  Layers, 
  ShieldCheck, 
  Sparkles,
  Terminal,
  FileCheck,
  Play,
  XCircle
} from "lucide-react";
import { Sidebar } from "@/components/Sidebar";
import { TaskComposer } from "@/components/TaskComposer";
import { ExecutionView } from "@/components/ExecutionView";
import { ResultView } from "@/components/ResultView";
import { DashboardView } from "@/components/DashboardView";
import { KnowledgeView } from "@/components/KnowledgeView";
import { ToolsView } from "@/components/ToolsView";
import { TasksListView } from "@/components/TasksListView";
import { EvaluationsView } from "@/components/EvaluationsView";
import { ArchitectureTourModal } from "@/components/ArchitectureTourModal";
import { useTaskStream } from "@/hooks/useTaskStream";

export default function App() {
  const [activeTab, setActiveTab] = useState("composer");
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);
  const [systemHealth, setSystemHealth] = useState<any>(null);
  const [isTourOpen, setIsTourOpen] = useState(false);
  const [scenarioError, setScenarioError] = useState<string | null>(null);
  const [launchingGoal, setLaunchingGoal] = useState<string>("");

  // Real-time SSE Stream Hook for active task
  const { task, events, isStreaming, refetch } = useTaskStream(activeTaskId);

  // Poll system health
  useEffect(() => {
    async function fetchHealth() {
      try {
        const res = await fetch("/api/health");
        if (res.ok) {
          const data = await res.json();
          setSystemHealth(data);
        }
      } catch (err) {
        console.error("Health check error", err);
      }
    }
    fetchHealth();
    const interval = setInterval(fetchHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const handleTaskCreated = (taskId: string) => {
    setScenarioError(null);
    setActiveTaskId(taskId);
    setActiveTab("execution");
  };

  const handleSelectTask = (taskId: string) => {
    setScenarioError(null);
    setActiveTaskId(taskId);
    setActiveTab("execution");
  };

  const handleRunScenario = async (prompt: string, tools: string[]) => {
    setScenarioError(null);
    setLaunchingGoal(prompt);
    setActiveTaskId(null);
    setActiveTab("execution");
    try {
      const res = await fetch("/api/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          goal: prompt,
          preferred_tools: tools,
          require_approval: false,
        }),
      });
      if (res.ok) {
        const data = await res.json();
        setActiveTaskId(data.id);
      } else {
        const err = await res.json().catch(() => ({}));
        const msg = err.detail || err.message || `Server returned error ${res.status}`;
        console.error("Scenario launch error", msg);
        setScenarioError(msg);
      }
    } catch (err: any) {
      console.error("Scenario launch error", err);
      setScenarioError(err.message || "Failed to communicate with agent engine");
    }
  };

  const handleCancelTask = async (taskId: string) => {
    try {
      await fetch(`/api/tasks/${taskId}/cancel`, { method: "POST" });
      await refetch();
    } catch (err) {
      console.error("Cancel task error", err);
    }
  };

  const handleApprove = async (taskId: string) => {
    try {
      await fetch(`/api/tasks/${taskId}/approve`, { method: "POST" });
      await refetch();
    } catch (err) {
      console.error("Approve error", err);
    }
  };

  const handleReject = async (taskId: string) => {
    try {
      await fetch(`/api/tasks/${taskId}/reject`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ approved: false, rejection_reason: "Rejected by user in UI" }),
      });
      await refetch();
    } catch (err) {
      console.error("Reject error", err);
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-background">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={(tab) => {
          setActiveTab(tab);
          if (tab === "composer") {
            setActiveTaskId(null);
          }
        }}
        systemStatus={systemHealth?.status || "healthy"}
      />

      {/* Main Command Center Canvas */}
      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden">
        {/* Top Header Bar */}
        <header className="min-h-[56px] lg:min-h-[64px] border-b border-surface-border bg-surface-50/40 backdrop-blur-md px-4 pl-14 lg:pl-6 lg:px-6 py-2 flex flex-wrap items-center justify-between gap-2 flex-shrink-0">
          <div className="flex items-center gap-3">
            <h1 className="text-xs lg:text-sm font-bold text-white tracking-wide uppercase font-mono">
              {activeTab === "execution"
                ? task?.status === "COMPLETED"
                  ? "Delivered Result & Evidence"
                  : "Active Execution Stream"
                : activeTab}
            </h1>
            {activeTaskId && activeTab === "execution" && (
              <span className="text-xs font-mono text-zinc-500 hidden sm:inline">
                [{activeTaskId.slice(0, 8)}]
              </span>
            )}
          </div>

          {/* Right Status Indicators */}
          <div className="flex items-center gap-2 lg:gap-3 text-xs flex-wrap">
            <div className="hidden md:flex items-center gap-2 px-3 py-1 rounded-lg bg-surface-100 border border-surface-border text-zinc-300 font-mono text-[11px]">
              <Cpu className="w-3.5 h-3.5 text-purple-400" />
              <span>{systemHealth?.llm?.provider?.toUpperCase() || "GROQ"}</span>
            </div>

            <div className="hidden md:flex items-center gap-2 px-3 py-1 rounded-lg bg-surface-100 border border-surface-border text-zinc-300 font-mono text-[11px]">
              <Database className="w-3.5 h-3.5 text-cyan-400" />
              <span>{systemHealth?.database?.dialect?.toUpperCase() || "SQL"}</span>
            </div>

            <button
              onClick={() => handleRunScenario(
                "Analyze sales_q3.csv, identify revenue drop causes, detect regional anomalies, and compile a report.",
                ["python_analysis", "report_generator"]
              )}
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-gradient-to-r from-emerald-600/25 to-cyan-600/25 hover:from-emerald-600/40 hover:to-cyan-600/40 text-emerald-300 border border-emerald-500/40 transition text-[10px] lg:text-[11px] font-mono shadow-sm group cursor-pointer"
              title="1-Click Launch: Autonomous Data Analyst Demo"
            >
              <Play className="w-3 h-3 fill-current text-cyan-400 group-hover:scale-110 transition-transform" />
              <span className="hidden sm:inline">1-Click Demo</span>
              <span className="sm:hidden">Demo</span>
            </button>

            <button
              onClick={() => setIsTourOpen(true)}
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-gradient-to-r from-indigo-600/25 to-purple-600/25 hover:from-indigo-600/40 hover:to-purple-600/40 text-indigo-200 border border-indigo-500/40 transition text-[10px] lg:text-[11px] font-mono shadow-sm group"
            >
              <Sparkles className="w-3.5 h-3.5 text-cyan-400 group-hover:rotate-12 transition-transform" />
              <span className="hidden sm:inline">Architecture Tour</span>
              <span className="sm:hidden">Tour</span>
            </button>

            <a
              href="/api/docs"
              target="_blank"
              rel="noreferrer"
              className="hidden sm:flex items-center gap-1.5 px-3 py-1 rounded-lg bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 transition text-[11px] font-mono"
            >
              <Terminal className="w-3.5 h-3.5" />
              <span>REST Docs</span>
            </a>
          </div>
        </header>

        {/* Scrollable Viewport Area */}
        <main className="flex-1 overflow-y-auto p-3 sm:p-5 md:p-6 lg:p-8">
          {activeTab === "composer" && (
            <TaskComposer 
              onTaskCreated={handleTaskCreated} 
              onLaunchDemo={handleRunScenario}
            />
          )}

          {activeTab === "execution" && (
            <>
              {scenarioError ? (
                <div className="max-w-xl mx-auto py-20 text-center space-y-4">
                  <div className="w-14 h-14 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center mx-auto">
                    <XCircle className="w-7 h-7" />
                  </div>
                  <div className="space-y-1">
                    <h3 className="text-base font-bold text-white tracking-wide">
                      Task Initialization Failed
                    </h3>
                    <p className="text-xs text-rose-300 font-mono bg-rose-500/10 p-3 rounded-xl border border-rose-500/20 max-w-md mx-auto">
                      {scenarioError}
                    </p>
                  </div>
                  <div className="flex items-center justify-center gap-3 pt-2">
                    <button
                      onClick={() => handleRunScenario(
                        launchingGoal || "Analyze sales_q3.csv, identify revenue drop causes, detect regional anomalies, and compile a report.",
                        ["python_analysis", "report_generator"]
                      )}
                      className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-mono transition shadow-md shadow-indigo-600/20 cursor-pointer"
                    >
                      Retry Task
                    </button>
                    <button
                      onClick={() => {
                        setScenarioError(null);
                        setActiveTab("composer");
                      }}
                      className="px-4 py-2 rounded-xl bg-surface-100 hover:bg-surface-200 text-zinc-300 text-xs font-mono transition border border-surface-border cursor-pointer"
                    >
                      Back to Composer
                    </button>
                  </div>
                </div>
              ) : !task ? (
                <div className="max-w-4xl mx-auto py-24 flex flex-col items-center justify-center text-center space-y-4">
                  <div className="relative">
                    <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/30 text-indigo-400 flex items-center justify-center animate-pulse shadow-lg shadow-indigo-500/10">
                      <Sparkles className="w-8 h-8 text-cyan-400" />
                    </div>
                  </div>
                  <div className="space-y-1.5 max-w-md">
                    <h3 className="text-base font-bold text-white tracking-wide">
                      Connecting to Autonomous Agent...
                    </h3>
                    <p className="text-xs text-zinc-400 font-mono">
                      Decomposing goal into execution plan & opening real-time SSE stream
                    </p>
                    {launchingGoal && (
                      <p className="text-[11px] text-zinc-500 font-mono italic truncate max-w-sm mx-auto pt-1">
                        "{launchingGoal}"
                      </p>
                    )}
                  </div>
                </div>
              ) : task.status === "COMPLETED" ? (
                <ResultView
                  task={task}
                  onBackToComposer={() => {
                    setActiveTaskId(null);
                    setScenarioError(null);
                    setActiveTab("composer");
                  }}
                />
              ) : (
                <ExecutionView
                  task={task}
                  events={events}
                  isStreaming={isStreaming}
                  onCancel={handleCancelTask}
                  onApprove={handleApprove}
                  onReject={handleReject}
                />
              )}
            </>
          )}

          {activeTab === "dashboard" && (
            <DashboardView
              onSelectTask={handleSelectTask}
              onNewTask={() => setActiveTab("composer")}
            />
          )}

          {activeTab === "tasks" && (
            <TasksListView onSelectTask={handleSelectTask} />
          )}

          {activeTab === "knowledge" && <KnowledgeView />}

          {activeTab === "tools" && <ToolsView />}

          {activeTab === "evaluations" && (
            <EvaluationsView onRunScenario={handleRunScenario} />
          )}
        </main>
      </div>

      {/* Interactive Architecture Tour Modal */}
      <ArchitectureTourModal
        isOpen={isTourOpen}
        onClose={() => setIsTourOpen(false)}
        onLaunchDemo={handleRunScenario}
      />
    </div>
  );
}
