"use client";

import { useEffect, useState } from "react";
import { 
  Wrench, 
  Search, 
  FileSpreadsheet, 
  Database, 
  Layers, 
  Github, 
  FileCheck, 
  FileText,
  ShieldCheck,
  CheckCircle2,
  Mail,
  Terminal
} from "lucide-react";
import { ToolDefinition } from "@/types";

export function ToolsView() {
  const [tools, setTools] = useState<ToolDefinition[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadTools() {
      try {
        const res = await fetch("/api/tools");
        if (res.ok) {
          const data = await res.json();
          setTools(data);
        }
      } catch (err) {
        console.error("Tools load error", err);
      } finally {
        setLoading(false);
      }
    }
    loadTools();
  }, []);

  const getToolIcon = (name: string) => {
    switch (name) {
      case "email_tool":
        return Mail;
      case "system_terminal":
        return Terminal;
      case "web_search":
        return Search;
      case "python_analysis":
        return FileSpreadsheet;
      case "sql_tool":
        return Database;
      case "ragforge_retriever":
        return Layers;
      case "github_analyzer":
        return Github;
      case "report_generator":
        return FileCheck;
      default:
        return FileText;
    }
  };

  return (
    <div className="max-w-6xl mx-auto w-full py-3 sm:py-6 space-y-5 sm:space-y-8">
      <div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">KIRA Tool Catalog & Permissions</h2>
        <p className="text-zinc-400 text-xs mt-1">
          Registered tools available for autonomous selection by the Agent Orchestrator. Every tool enforces input validation and permission bounds.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {tools.map((t) => {
          const Icon = getToolIcon(t.name);
          return (
            <div
              key={t.name}
              className="glass-panel p-5 rounded-2xl flex flex-col justify-between space-y-4 hover:border-surface-300 transition"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-3">
                  <div className="w-8 h-8 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
                    <Icon className="w-4 h-4" />
                  </div>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                    <span>{t.status}</span>
                  </span>
                </div>

                <h3 className="text-sm font-semibold text-white mb-1.5">{t.name}</h3>
                <p className="text-xs text-zinc-400 leading-relaxed">{t.description}</p>
              </div>

              <div className="pt-3 border-t border-surface-border flex items-center justify-between text-[11px] font-mono text-zinc-400">
                <span className="px-2 py-0.5 rounded bg-surface-200 text-zinc-300">
                  {t.category}
                </span>
                <span className="flex items-center gap-1 text-emerald-400">
                  <ShieldCheck className="w-3.5 h-3.5" />
                  <span>{t.risk_level}</span>
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
