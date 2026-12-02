"use client";

import { useEffect, useState } from "react";
import { FlaskConical, Play, WifiOff } from "lucide-react";
import { EvaluationScenario } from "@/types";
import { getTool } from "@/lib/catalog";
import { Badge, Button, Card, EmptyState, PageHeader, Skeleton } from "@/components/ui";

interface EvaluationsViewProps {
  onRunScenario: (prompt: string, tools: string[]) => void;
}

export function EvaluationsView({ onRunScenario }: EvaluationsViewProps) {
  const [scenarios, setScenarios] = useState<EvaluationScenario[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const res = await fetch("/api/evaluations");
        if (res.ok) setScenarios((await res.json()).scenarios || []);
      } catch (err) {
        console.error("Evaluations load error", err);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const toolsCovered = new Set(scenarios.flatMap((s) => s.expected_tools)).size;
  const categories = new Set(scenarios.map((s) => s.category)).size;

  return (
    <div className="space-y-8 animate-fade-in">
      <PageHeader
        title="Benchmarks"
        description="A fixed set of test scenarios used to check planning, tool choice and answer grounding. Run any of them live."
      />

      <dl className="grid grid-cols-3 gap-px rounded-xl overflow-hidden border border-surface-border bg-surface-border">
        {[
          ["Scenarios", scenarios.length],
          ["Categories", categories],
          ["Tools covered", toolsCovered],
        ].map(([label, value]) => (
          <div key={label as string} className="bg-surface-50 px-5 py-4">
            <dt className="text-xs text-zinc-500">{label}</dt>
            <dd className="mt-1 text-xl font-semibold text-white tabular-nums">
              {loading ? <Skeleton className="h-6 w-8" /> : value}
            </dd>
          </div>
        ))}
      </dl>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Card key={i} className="p-5 space-y-3">
              <Skeleton className="h-4 w-1/3" />
              <Skeleton className="h-12 w-full" />
            </Card>
          ))}
        </div>
      ) : scenarios.length === 0 ? (
        <Card>
          <EmptyState
            icon={WifiOff}
            title="Couldn’t load scenarios"
            description="The backend may be waking up. Refresh in a few seconds."
          />
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {scenarios.map((s) => (
            <Card key={s.id} className="p-5 flex flex-col">
              <div className="flex items-center justify-between gap-2">
                <Badge tone="indigo" className="capitalize">
                  {s.category.toLowerCase().replace(/_/g, " ")}
                </Badge>
                <span className="text-2xs font-mono text-zinc-600">{s.id}</span>
              </div>
              <h3 className="mt-3 text-sm font-semibold text-white">{s.name}</h3>
              <p className="mt-2 text-sm text-zinc-400 leading-relaxed flex-1">“{s.goal_prompt}”</p>
              <div className="mt-4 pt-3 border-t border-surface-border-subtle flex items-center justify-between gap-3">
                <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs text-zinc-500">
                  {s.expected_tools.map((id) => {
                    const t = getTool(id);
                    return (
                      <span key={id} className="inline-flex items-center gap-1">
                        <t.icon className="w-3 h-3" /> {t.short}
                      </span>
                    );
                  })}
                </div>
                <Button size="sm" icon={Play} onClick={() => onRunScenario(s.goal_prompt, s.expected_tools)}>
                  Run
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <p className="flex items-center gap-2 text-xs text-zinc-500">
        <FlaskConical className="w-3.5 h-3.5" />
        The offline evaluation harness lives in <code className="font-mono text-zinc-400">evaluation/</code> in the
        repository.
      </p>
    </div>
  );
}
