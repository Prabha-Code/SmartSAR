import React, { useEffect, useRef } from "react";
import type { ZoneState } from "../lib/types";

const COLORS: Record<string, string> = {
  empty: "#0f172a",
  obstacle: "#1e293b",
  risk: "#7c2d12",
  survivor: "#f59e0b"
};

export function GridCanvas({ zone }: { zone: ZoneState | null }) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    if (!zone || !canvasRef.current) {
      return;
    }

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    if (!ctx) {
      return;
    }

    const cellSize = Math.floor(canvas.width / zone.width);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (let y = 0; y < zone.height; y += 1) {
      for (let x = 0; x < zone.width; x += 1) {
        const cell = zone.grid[y][x];
        const explored = Math.min(zone.explored[y][x] / 6, 1);
        ctx.fillStyle = COLORS[cell];
        ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize);
        if (explored > 0) {
          ctx.fillStyle = `rgba(79, 195, 247, ${explored * 0.25})`;
          ctx.fillRect(x * cellSize, y * cellSize, cellSize, cellSize);
        }
      }
    }

    zone.agents.forEach((agent) => {
      const [x, y] = agent.position;
      ctx.fillStyle = agent.role === "scout" ? "#22d3ee" : "#34d399";
      ctx.beginPath();
      ctx.arc(
        x * cellSize + cellSize / 2,
        y * cellSize + cellSize / 2,
        cellSize / 2.3,
        0,
        Math.PI * 2
      );
      ctx.fill();

      ctx.strokeStyle = "rgba(248, 250, 252, 0.4)";
      ctx.beginPath();
      agent.trail.forEach((pos, index) => {
        const tx = pos[0] * cellSize + cellSize / 2;
        const ty = pos[1] * cellSize + cellSize / 2;
        if (index === 0) {
          ctx.moveTo(tx, ty);
        } else {
          ctx.lineTo(tx, ty);
        }
      });
      ctx.stroke();
    });
  }, [zone]);

  return (
    <div className="glow-card rounded-2xl p-4 h-[420px]">
      <div className="flex items-center justify-between mb-2 text-xs uppercase tracking-[0.2em] text-slate-400">
        <span>Live Grid</span>
        <span>{zone ? `${zone.width}x${zone.height}` : "No zone selected"}</span>
      </div>
      <canvas ref={canvasRef} width={900} height={420} className="grid-canvas rounded-xl" />
    </div>
  );
}
