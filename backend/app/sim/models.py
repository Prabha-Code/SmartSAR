from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

Position = Tuple[int, int]


class CellType(str, Enum):
    EMPTY = "empty"
    OBSTACLE = "obstacle"
    RISK = "risk"
    SURVIVOR = "survivor"


class AgentRole(str, Enum):
    SCOUT = "scout"
    RESCUER = "rescuer"


class AgentStatus(str, Enum):
    ACTIVE = "active"
    RESCUING = "rescuing"
    FAILED = "failed"


@dataclass
class AgentState:
    agent_id: str
    role: AgentRole
    position: Position
    energy: float
    vision: int
    status: AgentStatus = AgentStatus.ACTIVE
    target: Optional[Position] = None
    path: List[Position] = field(default_factory=list)
    last_decision: str = ""
    weights: Dict[str, float] = field(default_factory=lambda: {
        "explore": 1.0,
        "survivor": 1.3,
        "risk": -0.8,
    })
    trail: List[Position] = field(default_factory=list)
    failed_ticks: int = 0

    def to_dict(self) -> Dict:
        return {
            "id": self.agent_id,
            "role": self.role.value,
            "position": self.position,
            "energy": round(self.energy, 2),
            "vision": self.vision,
            "status": self.status.value,
            "target": self.target,
            "path": self.path,
            "lastDecision": self.last_decision,
            "trail": self.trail[-20:],
        }


@dataclass
class ZoneConfig:
    zone_id: str
    width: int
    height: int
    agent_count: int
    survivor_density: float
    obstacle_density: float
    risk_density: float


@dataclass
class ZoneMetrics:
    ticks: int = 0
    rescued: int = 0
    survivors_total: int = 0
    coverage: float = 0.0
    efficiency: float = 0.0
    agent_utilization: float = 0.0
    time_to_rescue: Optional[int] = None

    def to_dict(self) -> Dict:
        return {
            "ticks": self.ticks,
            "rescued": self.rescued,
            "survivorsTotal": self.survivors_total,
            "coverage": round(self.coverage, 2),
            "efficiency": round(self.efficiency, 2),
            "agentUtilization": round(self.agent_utilization, 2),
            "timeToRescue": self.time_to_rescue,
        }


@dataclass
class ZoneState:
    config: ZoneConfig
    grid: List[List[CellType]]
    explored: List[List[int]]
    agents: List[AgentState]
    known_survivors: List[Position] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    metrics: ZoneMetrics = field(default_factory=ZoneMetrics)

    def log(self, message: str) -> None:
        self.logs.append(message)
        if len(self.logs) > 80:
            self.logs = self.logs[-80:]

    def to_dict(self) -> Dict:
        return {
            "id": self.config.zone_id,
            "width": self.config.width,
            "height": self.config.height,
            "grid": [[cell.value for cell in row] for row in self.grid],
            "explored": self.explored,
            "agents": [agent.to_dict() for agent in self.agents],
            "knownSurvivors": self.known_survivors,
            "logs": self.logs,
            "metrics": self.metrics.to_dict(),
        }
