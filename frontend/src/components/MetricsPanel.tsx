import React from "react";
import type { ZoneMetrics } from "../lib/types";

interface MetricsPanelProps {
  metrics: ZoneMetrics | null;
}

export function MetricsPanel({ metrics }: MetricsPanelProps) {
  if (!metrics) {
    return (
      <div className="glow-card rounded-2xl p-4">
        <p className="text-sm text-slate-400">No metrics yet.</p>
      </div>
    );
  }

  return (
    <div className="glow-card rounded-2xl p-4 grid grid-cols-2 gap-3 text-sm">
      <div>
        <p className="text-slate-400">Rescued</p>
        <p className="text-lg font-semibold text-emerald-300">{metrics.rescued}</p>
      </div>
      <div>
        <p className="text-slate-400">Coverage</p>
        <p className="text-lg font-semibold text-haze-500">{Math.round(metrics.coverage * 100)}%</p>
      </div>
      <div>
        <p className="text-slate-400">Efficiency</p>
        <p className="text-lg font-semibold">{metrics.efficiency.toFixed(2)}</p>
      </div>
      <div>
        <p className="text-slate-400">Agent Utilization</p>
        <p className="text-lg font-semibold">{Math.round(metrics.agentUtilization * 100)}%</p>
      </div>
    </div>
  );
}
