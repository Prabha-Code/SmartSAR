import React from "react";

interface StatusPillProps {
  status: "connecting" | "open" | "closed" | "error";
}

const STYLES: Record<StatusPillProps["status"], string> = {
  connecting: "bg-amber-500/15 text-amber-200 border-amber-500/30",
  open: "bg-emerald-500/15 text-emerald-200 border-emerald-500/30",
  closed: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  error: "bg-rose-500/15 text-rose-200 border-rose-500/30"
};

const LABELS: Record<StatusPillProps["status"], string> = {
  connecting: "Connecting",
  open: "Connected",
  closed: "Disconnected",
  error: "Error"
};

export function StatusPill({ status }: StatusPillProps) {
  return (
    <span className={`px-3 py-1 rounded-full text-xs uppercase tracking-[0.2em] border ${STYLES[status]}`}>
      {LABELS[status]}
    </span>
  );
}
