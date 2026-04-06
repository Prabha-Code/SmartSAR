from __future__ import annotations

import heapq
from typing import Dict, List, Optional, Set, Tuple

from .models import CellType, Position


def heuristic(a: Position, b: Position) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def neighbors(pos: Position, width: int, height: int) -> List[Position]:
    x, y = pos
    candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [p for p in candidates if 0 <= p[0] < width and 0 <= p[1] < height]


def a_star(grid: List[List[CellType]], start: Position, goal: Position) -> Optional[List[Position]]:
    if start == goal:
        return []

    width = len(grid[0])
    height = len(grid)
    open_set: List[Tuple[int, Position]] = []
    heapq.heappush(open_set, (0, start))

    came_from: Dict[Position, Position] = {}
    g_score: Dict[Position, int] = {start: 0}
    f_score: Dict[Position, int] = {start: heuristic(start, goal)}
    visited: Set[Position] = set()

    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            return reconstruct_path(came_from, current)

        if current in visited:
            continue
        visited.add(current)

        for neighbor in neighbors(current, width, height):
            if grid[neighbor[1]][neighbor[0]] == CellType.OBSTACLE:
                continue
            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, 1_000_000):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return None


def reconstruct_path(came_from: Dict[Position, Position], current: Position) -> List[Position]:
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path
