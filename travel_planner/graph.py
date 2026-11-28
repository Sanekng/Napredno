"""Road graph and Dijkstra shortest-route search."""

from __future__ import annotations

import heapq
from dataclasses import dataclass


class UnknownCityError(ValueError):
    """Raised when a city is not in the graph."""


class NoRouteError(ValueError):
    """Raised when two cities are not connected by any road."""


@dataclass(frozen=True)
class Road:
    time_h: float
    cost_eur: float


@dataclass(frozen=True)
class Route:
    path: list[str]
    total_time_h: float
    total_cost_eur: float


class Graph:
    """Undirected weighted graph: cities are nodes, roads are edges."""

    def __init__(self) -> None:
        self._adj: dict[str, dict[str, Road]] = {}

    def add_road(self, a: str, b: str, time_h: float, cost_eur: float) -> None:
        if a == b:
            raise ValueError("A road must connect two different cities")
        if time_h <= 0:
            raise ValueError("Travel time must be positive")
        if cost_eur < 0:
            raise ValueError("Cost cannot be negative")
        road = Road(time_h, cost_eur)
        self._adj.setdefault(a, {})[b] = road
        self._adj.setdefault(b, {})[a] = road

    def cities(self) -> list[str]:
        return sorted(self._adj)

    def shortest_route(self, start: str, end: str, optimize: str = "time") -> Route:
        """Return the best route by 'time' or 'cost' (Dijkstra)."""
        if optimize not in ("time", "cost"):
            raise ValueError("optimize must be 'time' or 'cost'")
        for city in (start, end):
            if city not in self._adj:
                raise UnknownCityError(city)

        dist: dict[str, float] = {start: 0.0}
        prev: dict[str, str] = {}
        heap: list[tuple[float, str]] = [(0.0, start)]

        while heap:
            d, city = heapq.heappop(heap)
            if city == end:
                break
            if d > dist.get(city, float("inf")):
                continue  # outdated queue entry
            for neighbour, road in self._adj[city].items():
                weight = road.time_h if optimize == "time" else road.cost_eur
                new_d = d + weight
                if new_d < dist.get(neighbour, float("inf")):
                    dist[neighbour] = new_d
                    prev[neighbour] = city
                    heapq.heappush(heap, (new_d, neighbour))

        if end not in dist:
            raise NoRouteError(f"No route from {start} to {end}")

        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()

        roads = [self._adj[a][b] for a, b in zip(path, path[1:], strict=False)]
        total_time = sum(road.time_h for road in roads)
        total_cost = sum(road.cost_eur for road in roads)
        return Route(path, round(total_time, 2), round(total_cost, 2))
