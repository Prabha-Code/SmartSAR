import React from "react";

interface DebugPanelProps {
  logs: string[];
}

export function DebugPanel({ logs }: DebugPanelProps) {
  return (
    <div className="glow-card rounded-2xl p-4 space-y-2">
      <div className="flex items-center justify-between">
        <h3 className="text-sm uppercase tracking-[0.2em] text-slate-400">Agent Reasoning</h3>
        <span className="text-xs text-slate-500">Latest {logs.length}</span>
      </div>
      <div className="h-48 overflow-y-auto text-xs text-slate-300 font-mono space-y-1">
        {logs.length === 0 ? <p>No decisions yet.</p> : null}
        {logs.map((entry, index) => (
          <p key={`${entry}-${index}`}>{entry}</p>
        ))}
      </div>
    </div>
  );
}
