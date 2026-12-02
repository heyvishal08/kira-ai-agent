"use client";

import { useEffect, useState } from "react";
import { WifiOff } from "lucide-react";
import { ToolDefinition } from "@/types";
import { getTool } from "@/lib/catalog";
import { Badge, Card, EmptyState, PageHeader, Skeleton, type Tone } from "@/components/ui";

const RISK: Record<string, { label: string; tone: Tone; hint: string }> = {
  READ: { label: "Read-only", tone: "green", hint: "Cannot change anything" },
  ANALYZE: { label: "Sandboxed", tone: "green", hint: "Runs in an isolated process" },
  GENERATE: { label: "Generates files", tone: "cyan", hint: "Writes to the artifact store" },
  WRITE: { label: "Guarded write", tone: "amber", hint: "Destructive commands blocked" },
  EXTERNAL_ACTION: { label: "Needs approval", tone: "amber", hint: "Pauses for human sign-off" },
};

function titleCase(s: string) {
  return s.toLowerCase().replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}

export function ToolsView() {
  const [tools, setTools] = useState<ToolDefinition[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const res = await fetch("/api/tools");
        if (res.ok) setTools(await res.json());
      } catch (err) {
        console.error("Tools load error", err);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  return (
    <div className="space-y-8 animate-fade-in">
      <PageHeader
        title="Tools"
        description="What KIRA can use to get work done. Each tool validates its inputs and runs inside a permission boundary."
      />

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="p-5 space-y-3">
              <Skeleton className="h-9 w-9 rounded-lg" />
              <Skeleton className="h-4 w-1/2" />
              <Skeleton className="h-3 w-full" />
            </Card>
          ))}
        </div>
      ) : tools.length === 0 ? (
        <Card>
          <EmptyState
            icon={WifiOff}
            title="Couldn’t load tools"
            description="The backend may be waking up. Refresh in a few seconds."
          />
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {tools.map((t) => {
            const meta = getTool(t.name);
            const risk = RISK[t.risk_level] || { label: titleCase(t.risk_level), tone: "neutral" as Tone, hint: "" };
            const inputs = Object.keys(t.input_schema || {});
            return (
              <Card key={t.name} className="p-5 flex flex-col">
                <div className="flex items-start justify-between gap-3">
                  <div className="w-9 h-9 rounded-lg bg-surface-200 border border-surface-border flex items-center justify-center text-zinc-300">
                    <meta.icon className="w-4 h-4" />
                  </div>
                  <Badge tone={risk.tone}>{risk.label}</Badge>
                </div>
                <h3 className="mt-4 text-sm font-semibold text-white">{meta.label}</h3>
                <p className="text-2xs font-mono text-zinc-600 mt-0.5">{t.name}</p>
                <p className="mt-2 text-sm text-zinc-400 leading-relaxed flex-1">{t.description}</p>
                <div className="mt-4 pt-3 border-t border-surface-border-subtle flex items-center justify-between gap-2 text-xs text-zinc-500">
                  <span>{titleCase(t.category)}</span>
                  {inputs.length > 0 && (
                    <span className="font-mono truncate" title={inputs.join(", ")}>
                      {inputs.slice(0, 2).join(", ")}
                      {inputs.length > 2 && ` +${inputs.length - 2}`}
                    </span>
                  )}
                </div>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
