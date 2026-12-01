from math import inf

from hypothesis import given, strategies as st

from eulerlib.graph import dijkstra, min_dist, shortest_path


def reference_distances(n: int, weights: dict[tuple[int, int], int], source: int) -> list[float]:
    # Bellman-Ford on vertices 0..n-1; unreachable vertices stay at inf
    dist: list[float] = [inf] * n
    dist[source] = 0
    for _ in range(n):
        for (u, v), w in weights.items():
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
    return dist


@st.composite
def graphs(draw, max_weight=100):
    n = draw(st.integers(min_value=1, max_value=8))
    pairs = [(u, v) for u in range(n) for v in range(n) if u != v]
    chosen = draw(st.lists(st.sampled_from(pairs), unique=True)) if pairs else []
    weights = {e: draw(st.integers(min_value=0, max_value=max_weight)) for e in chosen}
    source = draw(st.integers(min_value=0, max_value=n - 1))
    return n, weights, source


def test_min_dist_picks_the_last_closest_vertex():
    dist = {0: 5, 1: 2, 2: 7, 3: 2}
    assert min_dist([0, 1, 2, 3], dist, 10**9) == 3


@given(graphs())
def test_dijkstra_matches_reference(graph):
    n, weights, source = graph
    assert dijkstra(source, range(n), weights) == reference_distances(n, weights, source)


def test_dijkstra_grid():
    # 2x2 grid, moving right or down, edge weight = value of the cell entered
    grid = [[1, 3], [2, 1]]
    E = {(0, 1): 3, (0, 2): 2, (1, 3): 1, (2, 3): 1}
    assert dijkstra(0, range(4), E) == [0, 3, 2, 3]
    assert grid[0][0] + dijkstra(0, range(4), E)[3] == 4


def test_dijkstra_large_weights_and_unreachable():
    assert dijkstra(0, range(4), {(0, 1): 10**12, (1, 2): 10**12}) == [0, 10**12, 2 * 10**12, inf]


@given(graphs())
def test_shortest_path_matches_reference(graph):
    n, weights, source = graph
    edges = {u: [v for (a, v) in weights if a == u] for u in range(n)}
    dist, prev = shortest_path(source, range(n), edges, weights)
    assert [dist[v] for v in range(n)] == reference_distances(n, weights, source)
    # Following prev from any reachable vertex leads back to the source with the right length
    for v in range(n):
        if dist[v] == inf:
            assert prev[v] is None
            continue
        length, u = 0, v
        while u != source:
            p = prev[u]
            assert p is not None
            length += weights[(p, u)]
            u = p
        assert length == dist[v]


def test_shortest_path_tuple_vertices():
    V = [(0, 0), (0, 1), (1, 1)]
    E = {(0, 0): [(0, 1), (1, 1)], (0, 1): [(1, 1)], (1, 1): []}
    W = {((0, 0), (0, 1)): 0.5, ((0, 0), (1, 1)): 2.0, ((0, 1), (1, 1)): 0.5}
    dist, prev = shortest_path((0, 0), V, E, W)
    assert dist == {(0, 0): 0, (0, 1): 0.5, (1, 1): 1.0}
    assert prev[(1, 1)] == (0, 1)


def test_shortest_path_large_weights():
    dist, _ = shortest_path(0, range(2), {0: [1], 1: []}, {(0, 1): 2 * 10**9})
    assert dist[1] == 2 * 10**9


def test_shortest_path_ignores_vertices_outside_the_list():
    # Edges to vertices not in the vertex list are skipped, and missing edge lists are empty
    dist, prev = shortest_path(0, [0, 1], {0: [1, 5]}, {(0, 1): 3, (0, 5): 1})
    assert dist == {0: 0, 1: 3}
    assert prev == {0: None, 1: 0}


def test_shortest_path_unorderable_vertices():
    a, b, c = object(), object(), object()
    dist, _ = shortest_path(a, [a, b, c], {a: [b, c], b: [c]}, {(a, b): 1, (a, c): 1, (b, c): 0})
    assert dist == {a: 0, b: 1, c: 1}
