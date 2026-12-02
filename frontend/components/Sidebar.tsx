"use client";

import { useState } from "react";
import {
  BookOpen,
  Bot,
  ExternalLink,
  FileText,
  FlaskConical,
  Github,
  History,
  LayoutDashboard,
  Menu,
  Plus,
  Wrench,
  X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { REPO_URL } from "@/lib/catalog";

export type TabId = "composer" | "execution" | "dashboard" | "tasks" | "knowledge" | "tools" | "evaluations";

interface SidebarProps {
  activeTab: string;
  setActiveTab: (tab: TabId) => void;
  onOpenTour: () => void;
  health?: any;
}

const NAV_GROUPS: { label: string; items: { id: TabId; label: string; icon: any }[] }[] = [
  {
    label: "Workspace",
    items: [
      { id: "dashboard", label: "Overview", icon: LayoutDashboard },
      { id: "tasks", label: "History", icon: History },
    ],
  },
  {
    label: "Resources",
    items: [
      { id: "knowledge", label: "Documents", icon: FileText },
      { id: "tools", label: "Tools", icon: Wrench },
      { id: "evaluations", label: "Benchmarks", icon: FlaskConical },
    ],
  },
];

export function Sidebar({ activeTab, setActiveTab, onOpenTour, health }: SidebarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const go = (id: TabId) => {
    setActiveTab(id);
    setMobileOpen(false);
  };

  const healthy = !health || health.status === "healthy";
  const online = !!health;

  const content = (
    <div className="flex flex-col h-full">
      {/* Brand */}
      <div className="flex items-center gap-2.5 px-2 h-14">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-sm">
          <Bot className="w-[18px] h-[18px] text-white" strokeWidth={2.25} />
        </div>
        <div className="leading-tight">
          <div className="text-sm font-semibold text-white tracking-tight">KIRA</div>
          <div className="text-2xs text-zinc-500">Autonomous task agent</div>
        </div>
      </div>

      {/* Primary action */}
      <button
        onClick={() => go("composer")}
        className={cn(
          "mt-3 w-full h-9 rounded-lg flex items-center gap-2 px-3 text-sm font-medium transition-colors",
          activeTab === "composer"
            ? "bg-indigo-500 text-white"
            : "bg-surface-200 text-zinc-100 hover:bg-surface-300 border border-surface-border"
        )}
      >
        <Plus className="w-4 h-4" />
        New task
      </button>

      {/* Nav */}
      <nav className="mt-6 space-y-6 flex-1">
        {NAV_GROUPS.map((group) => (
          <div key={group.label}>
            <div className="px-3 mb-1.5 text-2xs font-medium text-zinc-500">{group.label}</div>
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const Icon = item.icon;
                const active = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => go(item.id)}
                    aria-current={active ? "page" : undefined}
                    className={cn(
                      "w-full h-8 flex items-center gap-2.5 px-3 rounded-md text-sm transition-colors",
                      active
                        ? "bg-surface-200 text-white"
                        : "text-zinc-400 hover:text-zinc-100 hover:bg-surface-100"
                    )}
                  >
                    <Icon className={cn("w-4 h-4", active ? "text-indigo-400" : "text-zinc-500")} />
                    {item.label}
                  </button>
                );
              })}
            </div>
          </div>
        ))}

        <div>
          <div className="px-3 mb-1.5 text-2xs font-medium text-zinc-500">Learn</div>
          <div className="space-y-0.5">
            <button
              onClick={() => {
                onOpenTour();
                setMobileOpen(false);
              }}
              className="w-full h-8 flex items-center gap-2.5 px-3 rounded-md text-sm text-zinc-400 hover:text-zinc-100 hover:bg-surface-100 transition-colors"
            >
              <BookOpen className="w-4 h-4 text-zinc-500" />
              How it works
            </button>
            <a
              href="/api/docs"
              target="_blank"
              rel="noreferrer"
              className="w-full h-8 flex items-center gap-2.5 px-3 rounded-md text-sm text-zinc-400 hover:text-zinc-100 hover:bg-surface-100 transition-colors"
            >
              <ExternalLink className="w-4 h-4 text-zinc-500" />
              API reference
            </a>
            <a
              href={REPO_URL}
              target="_blank"
              rel="noreferrer"
              className="w-full h-8 flex items-center gap-2.5 px-3 rounded-md text-sm text-zinc-400 hover:text-zinc-100 hover:bg-surface-100 transition-colors"
            >
              <Github className="w-4 h-4 text-zinc-500" />
              Source code
            </a>
          </div>
        </div>
      </nav>

      {/* System status */}
      <div className="mt-4 rounded-lg border border-surface-border bg-surface-100 p-3">
        <div className="flex items-center gap-2 text-xs">
          <span
            className={cn(
              "w-2 h-2 rounded-full",
              !online ? "bg-zinc-500" : healthy ? "bg-emerald-400" : "bg-amber-400"
            )}
          />
          <span className="font-medium text-zinc-200">
            {!online ? "Connecting…" : healthy ? "All systems operational" : "Degraded"}
          </span>
        </div>
        {online && (
          <div className="mt-2 space-y-1 text-2xs text-zinc-500">
            <div className="flex justify-between gap-2">
              <span>Model</span>
              <span className="font-mono text-zinc-400 truncate">{health?.llm?.model || health?.llm?.provider || "—"}</span>
            </div>
            <div className="flex justify-between gap-2">
              <span>Database</span>
              <span className="font-mono text-zinc-400">{health?.database?.dialect || "—"}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile top bar */}
      <div className="lg:hidden fixed top-0 inset-x-0 z-40 h-14 flex items-center justify-between px-4 border-b border-surface-border bg-background/90 backdrop-blur">
        <button
          onClick={() => setMobileOpen(true)}
          className="w-9 h-9 -ml-2 rounded-lg flex items-center justify-center text-zinc-300 hover:bg-surface-200"
          aria-label="Open navigation"
        >
          <Menu className="w-5 h-5" />
        </button>
        <div className="flex items-center gap-2">
          <div className="w-6 h-6 rounded-md bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center">
            <Bot className="w-3.5 h-3.5 text-white" />
          </div>
          <span className="text-sm font-semibold text-white">KIRA</span>
        </div>
        <button
          onClick={() => go("composer")}
          className="w-9 h-9 -mr-2 rounded-lg flex items-center justify-center text-zinc-300 hover:bg-surface-200"
          aria-label="New task"
        >
          <Plus className="w-5 h-5" />
        </button>
      </div>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="lg:hidden fixed inset-0 z-50 bg-black/60" onClick={() => setMobileOpen(false)} />
      )}
      <aside
        className={cn(
          "lg:hidden fixed top-0 left-0 z-50 w-72 h-full bg-surface-50 border-r border-surface-border p-3 transition-transform duration-200",
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <button
          onClick={() => setMobileOpen(false)}
          className="absolute top-3.5 right-3 w-8 h-8 rounded-md flex items-center justify-center text-zinc-400 hover:bg-surface-200"
          aria-label="Close navigation"
        >
          <X className="w-4 h-4" />
        </button>
        {content}
      </aside>

      {/* Desktop */}
      <aside className="hidden lg:block w-60 flex-shrink-0 border-r border-surface-border bg-surface-50/60 p-3 h-screen sticky top-0">
        {content}
      </aside>
    </>
  );
}
