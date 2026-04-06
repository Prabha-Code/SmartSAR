import React, { useMemo, useState } from "react";
import { ControlPanel } from "./components/ControlPanel";
import { DebugPanel } from "./components/DebugPanel";
import { GridCanvas } from "./components/GridCanvas";
import { MetricsPanel } from "./components/MetricsPanel";
import { StatusPill } from "./components/StatusPill";
import { ZoneTabs } from "./components/ZoneTabs";
import { useSwarmSocket } from "./hooks/useSwarmSocket";

export default function App() {
  const { snapshot, api, status, lastError } = useSwarmSocket();
  const [activeZone, setActiveZone] = useState<string | null>(null);

  const zone = useMemo(() => {
    if (!snapshot.zones.length) {
      return null;
    }
    if (!activeZone) {
      return snapshot.zones[0];
    }
    return snapshot.zones.find((item) => item.id === activeZone) ?? snapshot.zones[0];
  }, [snapshot.zones, activeZone]);

  return (
    <div className="min-h-screen px-6 py-8 text-slate-100 app-shell">
      <header className="flex flex-col gap-6 mb-8">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-2">
            <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Swarm Search and Rescue</p>
            <h1 className="text-3xl md:text-5xl font-semibold">SwarmSAR Mission Console</h1>
            <p className="text-slate-300 max-w-2xl">
              Mission: coordinate autonomous responders across multiple disaster zones to locate survivors,
              minimize risk, and adapt the swarm strategy in real time.
            </p>
          </div>
          <div className="flex items-center gap-3">
            <StatusPill status={status} />
            <div className="text-xs text-slate-400">
              {lastError ? lastError : "Live telemetry stream"}
            </div>
          </div>
        </div>
        <div className="flex items-center justify-between gap-4 flex-wrap">
          <ZoneTabs zones={snapshot.zones} active={zone?.id ?? null} onSelect={setActiveZone} />
          <div className="text-xs uppercase tracking-[0.2em] text-slate-500">
            {snapshot.running ? "Simulation Active" : "Simulation Paused"}
          </div>
        </div>
      </header>

      <main className="grid xl:grid-cols-[320px_1fr_320px] gap-6">
        <div className="space-y-6">
          <ControlPanel
            running={snapshot.running}
            onStart={() => api.send("start")}
            onStop={() => api.send("stop")}
            onReset={(data) => api.send("reset", data)}
            onCommander={(text) => api.commander(text)}
          />
          <MetricsPanel metrics={zone?.metrics ?? null} />
        </div>

        <div className="space-y-6">
          <GridCanvas zone={zone} />
          <div className="glow-card rounded-2xl p-4 text-sm text-slate-300">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Explainability</p>
            <p className="mt-2">
              {zone?.agents[0]?.lastDecision ?? "Waiting for the first agent decision."}
            </p>
          </div>
        </div>

        <div className="space-y-6">
          <DebugPanel logs={zone?.logs ?? []} />
          <div className="glow-card rounded-2xl p-4 text-sm">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Zone Status</p>
            <p className="mt-2 text-slate-300">
              {zone
                ? `${zone.knownSurvivors.length} survivors reported, ${zone.agents.filter((a) => a.status === "failed").length} failures`
                : "No active zone"}
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
