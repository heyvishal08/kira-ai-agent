"use client";

import { useRef, useState } from "react";
import {
  ArrowRight,
  ArrowUp,
  CheckCircle2,
  ListChecks,
  Play,
  ShieldCheck,
  SlidersHorizontal,
  Sparkles,
  Wrench,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { DEMOS, TOOLS } from "@/lib/catalog";
import { Button } from "@/components/ui";

interface TaskComposerProps {
  onRun: (prompt: string, tools: string[], requireApproval?: boolean) => void;
  onOpenTour: () => void;
}

const STEPS = [
  { icon: ListChecks, title: "Plan", text: "Breaks your goal into small, ordered steps." },
  { icon: Wrench, title: "Execute", text: "Runs real tools — Python, SQL, web, documents." },
  { icon: ShieldCheck, title: "Verify", text: "A critic agent checks every claim against the evidence." },
  { icon: CheckCircle2, title: "Deliver", text: "You get an answer with sources you can click." },
];

export function TaskComposer({ onRun, onOpenTour }: TaskComposerProps) {
  const [goal, setGoal] = useState("");
  const [selectedTools, setSelectedTools] = useState<string[]>([]);
  const [requireApproval, setRequireApproval] = useState(false);
  const [showOptions, setShowOptions] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const toggleTool = (id: string) =>
    setSelectedTools((prev) => (prev.includes(id) ? prev.filter((t) => t !== id) : [...prev, id]));

  const submit = () => {
    if (!goal.trim()) return;
    onRun(goal, selectedTools, requireApproval);
  };

  const fillExample = (prompt: string, tools: string[]) => {
    setGoal(prompt);
    setSelectedTools(tools);
    textareaRef.current?.focus();
  };

  return (
    <div className="animate-fade-in">
      {/* Hero */}
      <section className="relative max-w-3xl mx-auto text-center pt-2 sm:pt-8">
        <div className="absolute inset-x-0 -top-10 h-64 bg-grid [mask-image:radial-gradient(ellipse_at_center,black,transparent_70%)] pointer-events-none" />
        <div className="relative">
          <button
            onClick={onOpenTour}
            className="inline-flex items-center gap-2 rounded-full border border-surface-border bg-surface-100 pl-1.5 pr-3 py-1 text-xs text-zinc-400 hover:text-zinc-200 hover:border-zinc-700 transition-colors"
          >
            <span className="rounded-full bg-indigo-500/15 text-indigo-300 px-2 py-0.5 font-medium">New</span>
            See how KIRA works
            <ArrowRight className="w-3 h-3" />
          </button>
          <h1 className="mt-5 text-3xl sm:text-4xl font-semibold tracking-tight text-white text-balance">
            What should KIRA get done?
          </h1>
          <p className="mt-3 text-base text-zinc-400 max-w-xl mx-auto text-balance">
            Describe a goal in plain English. KIRA plans it, runs real tools, checks its own work, and gives you an
            answer backed by sources.
          </p>
        </div>
      </section>

      {/* Composer */}
      <section className="relative max-w-3xl mx-auto mt-8">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submit();
          }}
          className="rounded-2xl border border-surface-border bg-surface-50 shadow-2xl shadow-black/40 focus-within:border-indigo-500/50 transition-colors"
        >
          <label htmlFor="goal" className="sr-only">
            Task goal
          </label>
          <textarea
            id="goal"
            ref={textareaRef}
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
                e.preventDefault();
                submit();
              }
            }}
            placeholder="e.g. Analyze sales_q3.csv and explain why revenue dropped last quarter"
            rows={3}
            className="block w-full resize-none bg-transparent px-5 pt-5 pb-2 text-[15px] leading-relaxed text-zinc-100 placeholder:text-zinc-500 focus:outline-none"
          />

          {selectedTools.length > 0 && !showOptions && (
            <div className="px-5 pb-1 flex flex-wrap gap-1.5">
              {selectedTools.map((id) => {
                const t = TOOLS.find((x) => x.id === id);
                return (
                  <span
                    key={id}
                    className="inline-flex items-center gap-1 rounded-md bg-indigo-500/10 px-2 py-0.5 text-xs text-indigo-300"
                  >
                    {t?.label || id}
                  </span>
                );
              })}
            </div>
          )}

          <div className="flex items-center justify-between gap-3 px-3 py-3">
            <button
              type="button"
              onClick={() => setShowOptions((v) => !v)}
              aria-expanded={showOptions}
              className={cn(
                "inline-flex items-center gap-1.5 h-8 px-2.5 rounded-lg text-xs transition-colors",
                showOptions ? "bg-surface-200 text-zinc-100" : "text-zinc-400 hover:text-zinc-100 hover:bg-surface-200"
              )}
            >
              <SlidersHorizontal className="w-3.5 h-3.5" />
              Options
              {(selectedTools.length > 0 || requireApproval) && (
                <span className="ml-0.5 w-1.5 h-1.5 rounded-full bg-indigo-400" />
              )}
            </button>

            <div className="flex items-center gap-3">
              <span className="hidden sm:inline text-2xs text-zinc-500">
                <kbd className="font-sans">Ctrl</kbd> + <kbd className="font-sans">Enter</kbd>
              </span>
              <Button type="submit" variant="primary" disabled={!goal.trim()} icon={ArrowUp}>
                Run task
              </Button>
            </div>
          </div>

          {showOptions && (
            <div className="border-t border-surface-border px-5 py-4 space-y-4 animate-fade-in">
              <div>
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-zinc-300">Tools to prefer</span>
                  {selectedTools.length > 0 ? (
                    <button
                      type="button"
                      onClick={() => setSelectedTools([])}
                      className="text-xs text-zinc-500 hover:text-zinc-300"
                    >
                      Clear
                    </button>
                  ) : (
                    <span className="text-xs text-zinc-500">Optional — KIRA picks automatically</span>
                  )}
                </div>
                <div className="mt-2.5 flex flex-wrap gap-1.5">
                  {TOOLS.map((t) => {
                    const active = selectedTools.includes(t.id);
                    const Icon = t.icon;
                    return (
                      <button
                        type="button"
                        key={t.id}
                        onClick={() => toggleTool(t.id)}
                        aria-pressed={active}
                        className={cn(
                          "inline-flex items-center gap-1.5 h-8 px-3 rounded-lg text-xs border transition-colors",
                          active
                            ? "bg-indigo-500/15 border-indigo-500/40 text-indigo-200"
                            : "border-surface-border text-zinc-400 hover:text-zinc-200 hover:bg-surface-200"
                        )}
                      >
                        <Icon className="w-3.5 h-3.5" />
                        {t.label}
                      </button>
                    );
                  })}
                </div>
              </div>

              <label className="flex items-start gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={requireApproval}
                  onChange={(e) => setRequireApproval(e.target.checked)}
                  className="mt-0.5 w-4 h-4 rounded border-zinc-600 bg-surface-200 accent-indigo-500"
                />
                <span>
                  <span className="block text-xs font-medium text-zinc-300">Ask me before external actions</span>
                  <span className="block text-xs text-zinc-500 mt-0.5">
                    KIRA pauses before sending emails or changing anything outside the sandbox.
                  </span>
                </span>
              </label>
            </div>
          )}
        </form>
      </section>

      {/* Examples */}
      <section className="max-w-5xl mx-auto mt-14">
        <div className="flex items-end justify-between gap-4 mb-4">
          <div>
            <h2 className="text-sm font-semibold text-white">Try an example</h2>
            <p className="text-sm text-zinc-500 mt-0.5">Each one runs end-to-end on real tools. Files and databases are bundled sample data.</p>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {DEMOS.map((demo, i) => {
            const Icon = demo.icon;
            return (
              <div
                key={demo.id}
                className={cn(
                  "group relative flex flex-col rounded-xl border border-surface-border bg-surface-50 p-4 transition-colors hover:border-zinc-700 hover:bg-surface-100",
                  i === 0 && "sm:col-span-2 lg:col-span-1"
                )}
              >
                <div className="flex items-start gap-3 flex-1">
                  <div className="w-9 h-9 flex-shrink-0 rounded-lg bg-surface-200 border border-surface-border flex items-center justify-center text-zinc-300 group-hover:text-indigo-300 transition-colors">
                    <Icon className="w-4 h-4" />
                  </div>
                  <div className="min-w-0">
                    <h3 className="text-sm font-medium text-zinc-100 flex items-center gap-2">
                      {demo.title}
                      {i === 0 && (
                        <span className="inline-flex items-center gap-1 rounded bg-indigo-500/15 px-1.5 py-px text-2xs font-medium text-indigo-300">
                          <Sparkles className="w-2.5 h-2.5" /> Popular
                        </span>
                      )}
                    </h3>
                    <p className="text-xs text-zinc-500 mt-1 leading-relaxed">{demo.description}</p>
                  </div>
                </div>
                <div className="mt-4 pt-3 border-t border-surface-border-subtle flex items-center justify-between gap-2">
                  <button
                    onClick={() => fillExample(demo.prompt, demo.tools)}
                    className="text-xs text-zinc-500 hover:text-zinc-200 transition-colors"
                  >
                    Edit prompt
                  </button>
                  <Button size="sm" variant="secondary" icon={Play} onClick={() => onRun(demo.prompt, demo.tools)}>
                    Run
                  </Button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* How it works */}
      <section className="max-w-5xl mx-auto mt-14 mb-4">
        <h2 className="text-sm font-semibold text-white mb-4">How it works</h2>
        <ol className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-px rounded-xl overflow-hidden border border-surface-border bg-surface-border">
          {STEPS.map((s, i) => {
            const Icon = s.icon;
            return (
              <li key={s.title} className="bg-surface-50 p-5">
                <div className="flex items-center gap-2 text-xs text-zinc-500">
                  <span className="font-mono">0{i + 1}</span>
                  <Icon className="w-3.5 h-3.5 text-indigo-400" />
                </div>
                <div className="mt-3 text-sm font-medium text-zinc-100">{s.title}</div>
                <p className="mt-1 text-xs text-zinc-500 leading-relaxed">{s.text}</p>
              </li>
            );
          })}
        </ol>
      </section>
    </div>
  );
}
