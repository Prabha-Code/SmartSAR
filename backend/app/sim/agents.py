from __future__ import annotations

import random
from typing import List, Optional, Tuple

from .models import AgentRole, AgentState, AgentStatus, CellType, Position, ZoneState
from .pathfinding import a_star, neighbors


def create_agents(zone: ZoneState) -> List[AgentState]:
    agents: List[AgentState] = []
    for idx in range(zone.config.agent_count):
        role = AgentRole.SCOUT if idx % 2 == 0 else AgentRole.RESCUER
        position = random_empty_cell(zone)
        vision = 5 if role == AgentRole.SCOUT else 4
        energy = 100.0 if role == AgentRole.RESCUER else 80.0
        agents.append(
            AgentState(
                agent_id=f"{zone.config.zone_id}-A{idx+1}",
                role=role,
                position=position,
                energy=energy,
                vision=vision,
            )
        )
    return agents


def random_empty_cell(zone: ZoneState) -> Position:
    while True:
        x = random.randint(0, zone.config.width - 1)
        y = random.randint(0, zone.config.height - 1)
        if zone.grid[y][x] == CellType.EMPTY:
            return (x, y)


def update_agents(zone: ZoneState) -> None:
    occupied = {agent.position for agent in zone.agents if agent.status != AgentStatus.FAILED}
    for agent in zone.agents:
        if agent.status == AgentStatus.FAILED:
            agent.failed_ticks += 1
            continue

        observe(agent, zone)
        if agent.energy <= 0:
            agent.status = AgentStatus.FAILED
            zone.log(f"{agent.agent_id} failed: out of energy")
            continue

        if agent.path:
            next_step = agent.path.pop(0)
            if next_step in occupied:
                agent.path = []
                agent.last_decision = "Paused to avoid collision"
            else:
                occupied.discard(agent.position)
                agent.position = next_step
                occupied.add(agent.position)
                agent.trail.append(agent.position)
                agent.energy -= 0.6
            continue

        decide_next_move(agent, zone)


def observe(agent: AgentState, zone: ZoneState) -> None:
    x0, y0 = agent.position
    for y in range(max(0, y0 - agent.vision), min(zone.config.height, y0 + agent.vision + 1)):
        for x in range(max(0, x0 - agent.vision), min(zone.config.width, x0 + agent.vision + 1)):
            zone.explored[y][x] += 1
            if zone.grid[y][x] == CellType.SURVIVOR and (x, y) not in zone.known_survivors:
                zone.known_survivors.append((x, y))
                zone.log(f"{agent.agent_id} spotted survivor at {(x, y)}")


def decide_next_move(agent: AgentState, zone: ZoneState) -> None:
    if zone.known_survivors:
        target = nearest_target(agent.position, zone.known_survivors)
        agent.target = target
        agent.path = a_star(zone.grid, agent.position, target) or []
        agent.last_decision = "Heading to known survivor"
        zone.log(f"{agent.agent_id} rerouting to survivor at {target}")
        return

    target = pick_exploration_target(agent, zone)
    if target is None:
        agent.last_decision = "Holding position; no viable targets"
        return

    agent.target = target
    agent.path = a_star(zone.grid, agent.position, target) or []
    agent.last_decision = "Closest unexplored zone"


def nearest_target(start: Position, targets: List[Position]) -> Position:
    return min(targets, key=lambda pos: abs(pos[0] - start[0]) + abs(pos[1] - start[1]))


def pick_exploration_target(agent: AgentState, zone: ZoneState) -> Optional[Position]:
    candidates: List[Tuple[float, Position]] = []
    for _ in range(120):
        x = random.randint(0, zone.config.width - 1)
        y = random.randint(0, zone.config.height - 1)
        if zone.grid[y][x] == CellType.OBSTACLE:
            continue
        explored = zone.explored[y][x]
        risk = 1 if zone.grid[y][x] == CellType.RISK else 0
        score = (
            agent.weights["explore"] * (1.0 / (1 + explored))
            + agent.weights["risk"] * risk
        )
        if agent.role == AgentRole.SCOUT:
            score += 0.1 * random.random()
        candidates.append((score, (x, y)))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def try_rescue(zone: ZoneState) -> None:
    survivors_left = []
    occupied = {agent.position for agent in zone.agents if agent.status != AgentStatus.FAILED}
    for survivor in zone.known_survivors:
        if survivor in occupied:
            zone.metrics.rescued += 1
            for agent in zone.agents:
                if agent.position == survivor and agent.status == AgentStatus.ACTIVE:
                    agent.status = AgentStatus.RESCUING
                    agent.last_decision = "Rescuing survivor"
                    agent.energy -= 2.0
                    adjust_weights(agent, success=True)
                    zone.log(f"{agent.agent_id} rescued survivor at {survivor}")
        else:
            survivors_left.append(survivor)

    zone.known_survivors = survivors_left


def adjust_weights(agent: AgentState, success: bool) -> None:
    if success:
        agent.weights["survivor"] = min(2.0, agent.weights["survivor"] + 0.05)
        agent.weights["risk"] = max(-1.2, agent.weights["risk"] - 0.02)
    else:
        agent.weights["explore"] = max(0.6, agent.weights["explore"] - 0.02)


def apply_failure(zone: ZoneState) -> None:
    for agent in zone.agents:
        if agent.status == AgentStatus.FAILED:
            continue
        x, y = agent.position
        risk_factor = 0.02 if zone.grid[y][x] == CellType.RISK else 0.005
        if random.random() < risk_factor:
            agent.status = AgentStatus.FAILED
            agent.last_decision = "Failure in hazardous zone"
            zone.log(f"{agent.agent_id} failed in hazard at {(x, y)}")


def update_rescuing_agents(zone: ZoneState) -> None:
    for agent in zone.agents:
        if agent.status == AgentStatus.RESCUING:
            agent.status = AgentStatus.ACTIVE
            agent.last_decision = "Returning to search"


def spread_awareness(zone: ZoneState) -> None:
    for agent in zone.agents:
        if agent.status == AgentStatus.FAILED:
            continue
        if agent.target and agent.target in zone.known_survivors:
            agent.last_decision = "Target confirmed by swarm memory"


def take_random_step(agent: AgentState, zone: ZoneState) -> None:
    options = [
        p
        for p in neighbors(agent.position, zone.config.width, zone.config.height)
        if zone.grid[p[1]][p[0]] != CellType.OBSTACLE
    ]
    if options:
        agent.position = random.choice(options)
        agent.trail.append(agent.position)
        agent.energy -= 0.4
