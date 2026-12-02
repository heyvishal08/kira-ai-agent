"use client";

import * as React from "react";
import {
  CheckCircle2,
  CircleDot,
  Clock,
  FileCheck,
  Layers,
  Loader2,
  RotateCcw,
  ShieldAlert,
  XCircle,
  type LucideIcon,
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { TaskStatus } from "@/types";

/* ------------------------------------------------------------------ */
/* Button                                                              */
/* ------------------------------------------------------------------ */

type ButtonVariant = "primary" | "secondary" | "ghost" | "danger" | "success";
type ButtonSize = "sm" | "md" | "lg";

const buttonVariants: Record<ButtonVariant, string> = {
  primary: "bg-indigo-500 text-white hover:bg-indigo-400 shadow-sm shadow-indigo-950/50",
  secondary: "bg-surface-200 text-zinc-200 hover:bg-surface-300 border border-surface-border",
  ghost: "text-zinc-400 hover:text-zinc-100 hover:bg-surface-200",
  danger: "bg-surface-200 text-zinc-300 hover:bg-rose-500/15 hover:text-rose-300 border border-surface-border",
  success: "bg-emerald-600 text-white hover:bg-emerald-500",
};

const buttonSizes: Record<ButtonSize, string> = {
  sm: "h-8 px-3 text-xs gap-1.5 rounded-lg",
  md: "h-9 px-4 text-sm gap-2 rounded-lg",
  lg: "h-11 px-5 text-sm gap-2 rounded-xl",
};

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
  icon?: LucideIcon;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = "secondary", size = "md", loading, icon: Icon, className, children, disabled, ...props },
  ref
) {
  return (
    <button
      ref={ref}
      disabled={disabled || loading}
      className={cn(
        "inline-flex items-center justify-center font-medium whitespace-nowrap transition-colors",
        "disabled:opacity-50 disabled:pointer-events-none",
        buttonVariants[variant],
        buttonSizes[size],
        className
      )}
      {...props}
    >
      {loading ? (
        <Loader2 className="w-4 h-4 animate-spin" />
      ) : Icon ? (
        <Icon className={size === "sm" ? "w-3.5 h-3.5" : "w-4 h-4"} />
      ) : null}
      {children}
    </button>
  );
});

/* ------------------------------------------------------------------ */
/* Card                                                                */
/* ------------------------------------------------------------------ */

export function Card({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("rounded-xl border border-surface-border bg-surface-50", className)} {...props} />;
}

export function CardHeader({
  title,
  description,
  icon: Icon,
  action,
  className,
}: {
  title: React.ReactNode;
  description?: React.ReactNode;
  icon?: LucideIcon;
  action?: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("flex items-start justify-between gap-4 px-5 py-4 border-b border-surface-border", className)}>
      <div className="flex items-start gap-3 min-w-0">
        {Icon && <Icon className="w-4 h-4 mt-0.5 text-zinc-400 flex-shrink-0" />}
        <div className="min-w-0">
          <h3 className="text-sm font-semibold text-zinc-100">{title}</h3>
          {description && <p className="text-xs text-zinc-500 mt-0.5">{description}</p>}
        </div>
      </div>
      {action}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Page header                                                         */
/* ------------------------------------------------------------------ */

export function PageHeader({
  title,
  description,
  actions,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-white">{title}</h1>
        {description && <p className="text-sm text-zinc-400 mt-1.5 max-w-2xl">{description}</p>}
      </div>
      {actions && <div className="flex items-center gap-2 flex-shrink-0">{actions}</div>}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Badge                                                               */
/* ------------------------------------------------------------------ */

export type Tone = "neutral" | "indigo" | "green" | "amber" | "red" | "cyan" | "purple";

const toneClasses: Record<Tone, string> = {
  neutral: "bg-zinc-500/10 text-zinc-300 ring-zinc-500/20",
  indigo: "bg-indigo-500/10 text-indigo-300 ring-indigo-500/25",
  green: "bg-emerald-500/10 text-emerald-300 ring-emerald-500/25",
  amber: "bg-amber-500/10 text-amber-300 ring-amber-500/25",
  red: "bg-rose-500/10 text-rose-300 ring-rose-500/25",
  cyan: "bg-cyan-500/10 text-cyan-300 ring-cyan-500/25",
  purple: "bg-purple-500/10 text-purple-300 ring-purple-500/25",
};

export function Badge({
  tone = "neutral",
  className,
  children,
  mono,
}: {
  tone?: Tone;
  className?: string;
  children: React.ReactNode;
  mono?: boolean;
}) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-2xs font-medium ring-1 ring-inset whitespace-nowrap",
        mono && "font-mono",
        toneClasses[tone],
        className
      )}
    >
      {children}
    </span>
  );
}

/* ------------------------------------------------------------------ */
/* Task status                                                         */
/* ------------------------------------------------------------------ */

export const STATUS_META: Record<TaskStatus, { label: string; tone: Tone; icon: LucideIcon; active?: boolean }> = {
  PENDING: { label: "Queued", tone: "neutral", icon: Clock, active: true },
  PLANNING: { label: "Planning", tone: "indigo", icon: Layers, active: true },
  WAITING_FOR_APPROVAL: { label: "Needs approval", tone: "amber", icon: ShieldAlert },
  EXECUTING: { label: "Running", tone: "cyan", icon: CircleDot, active: true },
  VERIFYING: { label: "Verifying", tone: "purple", icon: FileCheck, active: true },
  RETRYING: { label: "Retrying", tone: "amber", icon: RotateCcw, active: true },
  COMPLETED: { label: "Completed", tone: "green", icon: CheckCircle2 },
  FAILED: { label: "Failed", tone: "red", icon: XCircle },
  CANCELLED: { label: "Cancelled", tone: "neutral", icon: XCircle },
};

export function StatusBadge({ status, className }: { status: TaskStatus; className?: string }) {
  const meta = STATUS_META[status] ?? STATUS_META.PENDING;
  const Icon = meta.icon;
  return (
    <Badge tone={meta.tone} className={className}>
      {meta.active ? (
        <span className="relative flex w-1.5 h-1.5 mr-0.5">
          <span className="absolute inset-0 rounded-full bg-current opacity-60 animate-ping" />
          <span className="relative w-1.5 h-1.5 rounded-full bg-current" />
        </span>
      ) : (
        <Icon className="w-3 h-3" />
      )}
      {meta.label}
    </Badge>
  );
}

/* ------------------------------------------------------------------ */
/* Stat                                                                */
/* ------------------------------------------------------------------ */

export function Stat({
  label,
  value,
  hint,
  icon: Icon,
  loading,
}: {
  label: string;
  value: React.ReactNode;
  hint?: React.ReactNode;
  icon?: LucideIcon;
  loading?: boolean;
}) {
  return (
    <Card className="p-5">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-zinc-400">{label}</span>
        {Icon && <Icon className="w-4 h-4 text-zinc-500" />}
      </div>
      <div className="mt-3 text-2xl font-semibold tracking-tight text-white tabular-nums">
        {loading ? <Skeleton className="h-7 w-16" /> : value}
      </div>
      {hint && <div className="mt-1 text-xs text-zinc-500">{hint}</div>}
    </Card>
  );
}

/* ------------------------------------------------------------------ */
/* Empty / loading states                                              */
/* ------------------------------------------------------------------ */

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn("animate-pulse rounded-md bg-surface-200", className)} />;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  className,
}: {
  icon: LucideIcon;
  title: string;
  description?: string;
  action?: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("flex flex-col items-center justify-center text-center py-14 px-6", className)}>
      <div className="w-10 h-10 rounded-full bg-surface-200 border border-surface-border flex items-center justify-center text-zinc-400 mb-4">
        <Icon className="w-5 h-5" />
      </div>
      <h3 className="text-sm font-medium text-zinc-200">{title}</h3>
      {description && <p className="text-sm text-zinc-500 mt-1 max-w-sm">{description}</p>}
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export function ErrorBanner({ message, onDismiss }: { message: string; onDismiss?: () => void }) {
  return (
    <div className="flex items-start justify-between gap-3 rounded-lg border border-rose-500/25 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
      <div className="flex items-start gap-2.5">
        <XCircle className="w-4 h-4 mt-0.5 text-rose-400 flex-shrink-0" />
        <span>{message}</span>
      </div>
      {onDismiss && (
        <button onClick={onDismiss} className="text-rose-300/70 hover:text-rose-200 text-xs" aria-label="Dismiss">
          Dismiss
        </button>
      )}
    </div>
  );
}
