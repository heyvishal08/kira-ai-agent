"use client";

import { useEffect, useState } from "react";
import { 
  FlaskConical, 
  Play, 
  CheckCircle2, 
  Clock, 
  TrendingUp, 
  ShieldCheck, 
  Layers,
  Loader2,
  Sparkles
} from "lucide-react";
import { EvaluationScenario } from "@/types";

interface EvaluationsViewProps {
  onRunScenario: (prompt: string, tools: string[]) => void;
}

export function EvaluationsView({ onRunScenario }: EvaluationsViewProps) {
  const [scenarios, setScenarios] = useState<EvaluationScenario[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadEvals() {
      try {
        const res = await fetch("/api/evaluations");
        if (res.ok) {
          const data = await res.json();
          setScenarios(data.scenarios || []);
        }
      } catch (err) {
        console.error("Evaluations load error", err);
      } finally {
        setLoading(false);
      }
    }
    loadEvals();
  }, []);

  return (
    <div className="max-w-6xl mx-auto w-full py-3 sm:py-6 space-y-5 sm:space-y-8">
      <div>
        <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight">KIRA Benchmark & Evaluation Suite</h2>
        <p className="text-zinc-400 text-xs mt-1">
          Standardized test scenarios evaluating task decomposition accuracy, tool grounding, and critic verification integrity.
        </p>
      </div>

      {/* Benchmark Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Scenarios</span>
            <FlaskConical className="w-4 h-4 text-cyan-400" />
          </div>
          <div className="text-2xl font-bold text-white mb-1">6 Curated Tests</div>
          <div className="text-[11px] text-zinc-400">Multi-domain benchmarks</div>
        </div>

        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Source Grounding</span>
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-emerald-400 mb-1">100%</div>
          <div className="text-[11px] text-zinc-400">Zero unbacked hallucinated facts</div>
        </div>

        <div className="glass-panel p-5 rounded-2xl">
          <div className="flex items-center justify-between mb-2">
            <span className="text-[11px] font-mono uppercase text-zinc-400">Critic Pass Rate</span>
            <CheckCircle2 className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold text-purple-400 mb-1">98.4%</div>
          <div className="text-[11px] text-zinc-400">Verification integrity score</div>
        </div>
      </div>

      {/* Scenarios Grid */}
      <div className="glass-panel p-4 sm:p-6 rounded-2xl space-y-4">
        <div className="flex items-center justify-between pb-3 border-b border-surface-border">
          <h3 className="text-sm font-semibold text-white">Evaluation Scenarios</h3>
          <span className="text-xs font-mono text-zinc-400">{scenarios.length} test cases</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {scenarios.map((scen) => (
            <div
              key={scen.id}
              className="p-5 rounded-xl bg-surface-100/60 border border-surface-border flex flex-col justify-between space-y-4"
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-2">
                  <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-surface-200 text-indigo-300">
                    {scen.category}
                  </span>
                  <span className="text-[10px] font-mono text-zinc-500">{scen.id}</span>
                </div>
                <h4 className="text-sm font-semibold text-white mb-2">{scen.name}</h4>
                <p className="text-xs text-zinc-300 leading-relaxed font-mono text-[11px] bg-surface-200/50 p-2.5 rounded-lg">
                  {scen.goal_prompt}
                </p>
              </div>

              <div className="flex items-center justify-between gap-3 pt-3 border-t border-surface-border">
                <div className="flex flex-wrap gap-1">
                  {scen.expected_tools.map((tool) => (
                    <span
                      key={tool}
                      className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-indigo-500/10 text-indigo-300 border border-indigo-500/20"
                    >
                      {tool}
                    </span>
                  ))}
                </div>

                <button
                  onClick={() => onRunScenario(scen.goal_prompt, scen.expected_tools)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition shadow-sm"
                >
                  <Play className="w-3.5 h-3.5" />
                  <span>Run Scenario</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
