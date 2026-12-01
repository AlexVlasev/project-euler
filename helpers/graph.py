from collections.abc import Iterable, Sequence, Mapping

from helpers.constants import billion

Vertices = Iterable[object]
Edges = Sequence[Iterable[object]]
Weight = Mapping[tuple[object, object], int | float]


def min_dist(queue, dist, big_num):
    best = big_num
    ind = 0
    for k in range(len(queue)):
        v = queue[k]
        if dist[v] <= best:
            best = dist[v]
            ind = v
        # print("index is {}".format(ind))
    # print("best is {} for {}, index {}".format(best, dist, ind))
    return ind


def shortest_path(source: object, V: Vertices, E: Edges, W: Weight):
    dist = dict()
    prev = dict()
    queue = []

    for v in V:
        dist[v] = 0 if v == source else billion
        prev[v] = None
        queue.append(v)

    while queue:
        queue.sort(key=lambda x: dist[x])
        u = queue.pop(0)
        for v in E[u]:
            if v not in queue:
                continue
            alt = dist[u] + W[(u, v)]
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
    return dist, prev


def neighbors(u, V, E):
    hood = []
    for v in V:
        if (u, v) in E:
            hood.append(u)
    return hood


def dijkstra(s, V, E, big_num: int = billion):
    dist = [big_num for _ in V]
    dist[s] = 0
    visited = []
    queue = [v for v in V]
    adjacency = [[u for u in V if (v, u) in E] for v in V]
    while len(queue) != 0:
        u = min_dist(queue, dist, big_num)
        # print(u, visited, queue, adjacency[u])
        visited.append(u)
        queue.remove(u)
        for v in adjacency[u]:
            d = dist[u] + E[(u, v)]
            if dist[v] > d:
                dist[v] = d
    return dist
