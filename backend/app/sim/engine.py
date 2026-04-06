from __future__ import annotations

import asyncio
import random
from typing import Dict, List

from .agents import (
    apply_failure,
    create_agents,
    try_rescue,
    update_agents,
    update_rescuing_agents,
)
from .models import CellType, ZoneConfig, ZoneMetrics, ZoneState


class SimulationEngine:
    def __init__(self) -> None:
        self.running = False
        self.tick_rate = 0.5
        self.zones: Dict[str, ZoneState] = {}

    def configure(self, zone_count: int, width: int, height: int, agent_count: int, survivor_density: float) -> None:
        self.zones = {}
        for idx in range(zone_count):
            zone_id = f"Z{idx+1}"
            config = ZoneConfig(
                zone_id=zone_id,
                width=width,
                height=height,
                agent_count=agent_count,
                survivor_density=survivor_density,
                obstacle_density=0.12,
                risk_density=0.06,
            )
            zone_state = self._generate_zone(config)
            zone_state.agents = create_agents(zone_state)
            zone_state.metrics.survivors_total = sum(
                1 for row in zone_state.grid for cell in row if cell == CellType.SURVIVOR
            )
            self.zones[zone_id] = zone_state

    async def run_loop(self) -> None:
        while True:
            if self.running:
                self.step()
            await asyncio.sleep(self.tick_rate)

    def step(self) -> None:
        for zone in self.zones.values():
            update_agents(zone)
            try_rescue(zone)
            apply_failure(zone)
            update_rescuing_agents(zone)
            zone.metrics.ticks += 1
            self._update_metrics(zone)

    def _update_metrics(self, zone: ZoneState) -> None:
        total_cells = zone.config.width * zone.config.height
        explored_cells = sum(1 for row in zone.explored for cell in row if cell > 0)
        zone.metrics.coverage = explored_cells / total_cells if total_cells else 0.0
        zone.metrics.agent_utilization = sum(1 for agent in zone.agents if agent.energy > 0) / max(
            len(zone.agents), 1
        )
        zone.metrics.efficiency = zone.metrics.rescued / max(zone.metrics.ticks, 1)
        if zone.metrics.rescued >= zone.metrics.survivors_total and zone.metrics.time_to_rescue is None:
            zone.metrics.time_to_rescue = zone.metrics.ticks

    def _generate_zone(self, config: ZoneConfig) -> ZoneState:
        grid: List[List[CellType]] = []
        explored: List[List[int]] = []
        for _ in range(config.height):
            grid_row: List[CellType] = []
            explore_row: List[int] = []
            for _ in range(config.width):
                roll = random.random()
                if roll < config.obstacle_density:
                    grid_row.append(CellType.OBSTACLE)
                elif roll < config.obstacle_density + config.risk_density:
                    grid_row.append(CellType.RISK)
                elif roll < config.obstacle_density + config.risk_density + config.survivor_density:
                    grid_row.append(CellType.SURVIVOR)
                else:
                    grid_row.append(CellType.EMPTY)
                explore_row.append(0)
            grid.append(grid_row)
            explored.append(explore_row)

        return ZoneState(config=config, grid=grid, explored=explored, agents=[], metrics=ZoneMetrics())

    def snapshot(self) -> Dict:
        return {
            "running": self.running,
            "zones": [zone.to_dict() for zone in self.zones.values()],
        }
