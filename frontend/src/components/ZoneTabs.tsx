import React from "react";

interface ZoneTabsProps {
  zones: { id: string }[];
  active: string | null;
  onSelect: (id: string) => void;
}

export function ZoneTabs({ zones, active, onSelect }: ZoneTabsProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {zones.map((zone) => (
        <button
          key={zone.id}
          className={`px-3 py-1 rounded-full text-xs uppercase tracking-[0.2em] ${
            active === zone.id ? "bg-ember-500/30 text-ember-500" : "bg-slate-900 text-slate-400"
          }`}
          onClick={() => onSelect(zone.id)}
        >
          {zone.id}
        </button>
      ))}
    </div>
  );
}
