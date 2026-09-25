"use client";

import { 
  LayoutDashboard, 
  PlusCircle, 
  ListTodo, 
  FileText, 
  Wrench, 
  FlaskConical, 
  Settings, 
  Bot,
  ShieldCheck,
  ChevronRight
} from "lucide-react";
import { cn } from "@/lib/utils";

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  systemStatus?: string;
}

export function Sidebar({ activeTab, setActiveTab, systemStatus = "healthy" }: SidebarProps) {
  const navItems = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "composer", label: "New Task", icon: PlusCircle, highlight: true },
    { id: "tasks", label: "Task History", icon: ListTodo },
    { id: "knowledge", label: "Knowledge Base", icon: FileText },
    { id: "tools", label: "Tool Catalog", icon: Wrench },
    { id: "evaluations", label: "Evaluations", icon: FlaskConical },
  ];

  return (
    <aside className="w-64 border-r border-surface-border bg-surface-50/50 backdrop-blur-xl flex flex-col justify-between p-4 flex-shrink-0 min-h-screen">
      <div>
        {/* Brand Header */}
        <div className="flex items-center gap-3 px-2 py-3 mb-6">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Bot className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="font-bold text-base tracking-wider text-white">KIRA</span>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                CORE
              </span>
            </div>
            <p className="text-[11px] text-zinc-400">Autonomous AI Task Agent</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={cn(
                  "w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-xs font-medium transition-all group",
                  isActive
                    ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/25"
                    : item.highlight
                    ? "bg-surface-100 hover:bg-surface-200 text-indigo-300 border border-indigo-500/20"
                    : "text-zinc-400 hover:text-zinc-200 hover:bg-surface-100"
                )}
              >
                <div className="flex items-center gap-2.5">
                  <Icon className={cn("w-4 h-4", isActive ? "text-white" : "text-zinc-400 group-hover:text-zinc-200")} />
                  <span>{item.label}</span>
                </div>
                {isActive && <ChevronRight className="w-3.5 h-3.5 opacity-80" />}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Bottom Telemetry Pill */}
      <div className="pt-4 border-t border-surface-border">
        <div className="p-3 rounded-xl bg-surface-100/60 border border-surface-border text-xs">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[10px] uppercase font-mono tracking-wider text-zinc-400">Engine State</span>
            <div className="flex items-center gap-1.5">
              <span
                className={cn(
                  "w-2 h-2 rounded-full",
                  systemStatus === "healthy" ? "bg-emerald-400 shadow-[0_0_6px_#34d399]" : "bg-amber-400"
                )}
              />
              <span className="text-[10px] font-mono text-zinc-300">
                {systemStatus.toUpperCase()}
              </span>
            </div>
          </div>
          <div className="text-[11px] text-zinc-400 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Sandbox & Critic Active</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
