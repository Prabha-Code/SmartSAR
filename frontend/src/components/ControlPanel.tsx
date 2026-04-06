import React, { useState } from "react";

interface ControlPanelProps {
  running: boolean;
  onStart: () => void;
  onStop: () => void;
  onReset: (config: Record<string, number>) => void;
  onCommander: (text: string) => void;
}

export function ControlPanel({ running, onStart, onStop, onReset, onCommander }: ControlPanelProps) {
  const [zoneCount, setZoneCount] = useState(3);
  const [width, setWidth] = useState(32);
  const [height, setHeight] = useState(20);
  const [agentCount, setAgentCount] = useState(8);
  const [survivorDensity, setSurvivorDensity] = useState(0.06);
  const [commandText, setCommandText] = useState("Deploy 3 scouts to zone 1");

  return (
    <div className="glow-card rounded-2xl p-5 space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Simulation</p>
          <h2 className="text-lg font-semibold">Mission Control</h2>
        </div>
        <div className="flex gap-2">
          <button
            className="px-4 py-2 rounded-full bg-emerald-500/20 text-emerald-200 text-sm"
            onClick={onStart}
            disabled={running}
          >
            Start
          </button>
          <button
            className="px-4 py-2 rounded-full bg-rose-500/20 text-rose-200 text-sm"
            onClick={onStop}
            disabled={!running}
          >
            Stop
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 text-sm">
        <label className="flex flex-col gap-1">
          <span className="text-slate-400">Zones</span>
          <input
            type="number"
            min={1}
            max={6}
            value={zoneCount}
            onChange={(event) => setZoneCount(Number(event.target.value))}
            className="rounded-lg bg-slate-900 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-slate-400">Agents</span>
          <input
            type="number"
            min={2}
            max={24}
            value={agentCount}
            onChange={(event) => setAgentCount(Number(event.target.value))}
            className="rounded-lg bg-slate-900 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-slate-400">Width</span>
          <input
            type="number"
            min={16}
            max={64}
            value={width}
            onChange={(event) => setWidth(Number(event.target.value))}
            className="rounded-lg bg-slate-900 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1">
          <span className="text-slate-400">Height</span>
          <input
            type="number"
            min={16}
            max={48}
            value={height}
            onChange={(event) => setHeight(Number(event.target.value))}
            className="rounded-lg bg-slate-900 px-3 py-2"
          />
        </label>
        <label className="flex flex-col gap-1 col-span-2">
          <span className="text-slate-400">Survivor Density</span>
          <input
            type="number"
            min={0.02}
            max={0.2}
            step={0.01}
            value={survivorDensity}
            onChange={(event) => setSurvivorDensity(Number(event.target.value))}
            className="rounded-lg bg-slate-900 px-3 py-2"
          />
        </label>
      </div>

      <button
        className="w-full px-4 py-2 rounded-xl bg-ember-500/30 text-ember-500 text-sm"
        onClick={() => onReset({ zoneCount, width, height, agentCount, survivorDensity })}
      >
        Reset Environment
      </button>

      <div className="space-y-2">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-400">Commander</p>
        <div className="flex gap-2">
          <input
            value={commandText}
            onChange={(event) => setCommandText(event.target.value)}
            className="flex-1 rounded-lg bg-slate-900 px-3 py-2 text-sm"
          />
          <button
            className="px-3 py-2 rounded-lg bg-haze-500/20 text-haze-500 text-sm"
            onClick={() => onCommander(commandText)}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
