export type CellType = "empty" | "obstacle" | "risk" | "survivor";

export interface AgentState {
  id: string;
  role: "scout" | "rescuer";
  position: [number, number];
  energy: number;
  vision: number;
  status: "active" | "failed" | "rescuing";
  target: [number, number] | null;
  path: [number, number][];
  lastDecision: string;
  trail: [number, number][];
}

export interface ZoneMetrics {
  ticks: number;
  rescued: number;
  survivorsTotal: number;
  coverage: number;
  efficiency: number;
  agentUtilization: number;
  timeToRescue: number | null;
}

export interface ZoneState {
  id: string;
  width: number;
  height: number;
  grid: CellType[][];
  explored: number[][];
  agents: AgentState[];
  knownSurvivors: [number, number][];
  logs: string[];
  metrics: ZoneMetrics;
}

export interface SwarmSnapshot {
  running: boolean;
  zones: ZoneState[];
}
