import heapq as hq
from collections.abc import Hashable, Iterable, Mapping
from itertools import count
from math import inf


def shortest_path[V: Hashable](
    source: V,
    vertices: Iterable[V],
    edges: Mapping[V, Iterable[V]],
    weights: Mapping[tuple[V, V], float],
) -> tuple[dict[V, float], dict[V, V | None]]:
    """
    Dijkstra's algorithm with a heap. edges maps each vertex to its neighbors and
    weights maps each edge (u, v) to its weight. Unreachable vertices get distance inf.
    """
    dist: dict[V, float] = {v: inf for v in vertices}
    prev: dict[V, V | None] = {v: None for v in dist}
    dist[source] = 0

    # The counter breaks ties, so vertices never need to be comparable
    tie = count()
    heap: list[tuple[float, int, V]] = [(0, next(tie), source)]
    done = set()
    while heap:
        d, _, u = hq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        for v in edges.get(u, ()):
            if v not in dist or v in done:
                continue
            alt = d + weights[(u, v)]
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                hq.heappush(heap, (alt, next(tie), v))
    return dist, prev


def dijkstra(s: int, V: Iterable[int], E: Mapping[tuple[int, int], float]) -> list[float]:
    """Distances from s, as a list indexed by vertex. E maps each edge (u, v) to its weight."""
    vertices = list(V)
    adjacency: dict[int, list[int]] = {v: [] for v in vertices}
    for u, v in E:
        if u in adjacency:
            adjacency[u].append(v)
    dist, _ = shortest_path(s, vertices, adjacency, E)
    return [dist[v] for v in vertices]


def mst_prim[V: Hashable](
    vertices: Iterable[V],
    edges: Mapping[V, Iterable[V]],
    weights: Mapping[tuple[V, V], float],
):
    cheapest_cost = {v: inf for v in vertices}
    cheapest_edge: dict[V, None | tuple[V, V]] = {v: None for v in vertices}
    explored = set()
    unexplored = {v for v in vertices}

    start = list(unexplored)[0]
    cheapest_cost[start] = 0

    while unexplored:
        current = min(unexplored, key=lambda v: cheapest_cost[v])
        unexplored.remove(current)
        explored.add(current)

        for neighbor in edges[current]:
            if neighbor not in unexplored:
                continue

            weight = weights[(current, neighbor)]
            if weight >= cheapest_cost[neighbor]:
                continue

            cheapest_cost[neighbor] = weight
            cheapest_edge[neighbor] = (current, neighbor)

    result_edges = list()
    for vertex in vertices:
        if cheapest_edge[vertex]:
            result_edges.append(cheapest_edge[vertex])

    return result_edges


# type: ignore


# UNUSED: not imported by any solution; kept for reference.


def min_dist(queue, dist, big_num):
    best = big_num
    ind = 0
    for k in range(len(queue)):
        v = queue[k]
        if dist[v] <= best:
            best = dist[v]
            ind = v
    return ind
