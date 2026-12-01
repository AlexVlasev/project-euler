from functools import cache
from itertools import combinations

import pytest
from hypothesis import given, strategies as st

import eulerlib.combinatorics.partitions as pt
from eulerlib.combinatorics.partitions import (
    Partitions,
    PartitionsFromList,
    count_partitions,
    get_partition_tuples_cached,
    get_partitions,
    num_partitions,
    partition2,
    partition_a_list,
    partitions,
    partitions_partial_cached,
)


@cache
def reference_count(n: int, parts: tuple[int, ...]) -> int:
    # Partitions of n into parts from a sorted tuple, each usable any number of times
    if n == 0:
        return 1
    if n < 0 or not parts:
        return 0
    return reference_count(n - parts[0], parts) + reference_count(n, parts[1:])


def reference_partitions(n: int, limit: int) -> list[list[int]]:
    if n == 0:
        return [[]]
    return [[k, *p] for k in range(min(n, limit), 0, -1) for p in reference_partitions(n - k, k)]


def reference_multiset_count(target: int, elements: tuple[int, ...]) -> int:
    # Distinct sub-multisets of elements that sum to target
    found = set()
    for r in range(len(elements) + 1):
        for combo in combinations(elements, r):
            if sum(combo) == target:
                found.add(tuple(sorted(combo)))
    return len(found)


P = [reference_count(n, tuple(range(1, n + 1))) for n in range(200)]


# The partition function p(n)


@pytest.mark.parametrize('n', [0, 1, 2, 5, 10, 50, 100, 199])
def test_partitions(n):
    assert partitions(n) == P[n]


def test_partitions_negative():
    assert partitions(-3) == 0


def test_partitions_large():
    # p(1000), built up incrementally so the recursion stays shallow
    values = [partitions(n) for n in range(1001)]
    assert values[1000] == 24061467864032622473692149727991


@pytest.mark.parametrize('n', [0, 1, 2, 5, 10, 50, 100, 199])
def test_num_partitions(n):
    assert num_partitions(n) == P[n]


# Partitions into given parts


part_sets = st.lists(st.integers(1, 12), min_size=1, max_size=5, unique=True)


@given(st.integers(0, 60), part_sets)
def test_partitions_from_list(n, parts):
    worker = PartitionsFromList(sorted(parts))
    assert worker.partition(n) == reference_count(n, tuple(sorted(parts, reverse=True)))


@given(st.integers(0, 60), part_sets)
def test_partitions_from_unsorted_list(n, parts):
    worker = PartitionsFromList(parts)
    assert worker.partition(n) == reference_count(n, tuple(sorted(parts, reverse=True)))


@given(st.integers(0, 60), part_sets)
def test_partition2(n, parts):
    assert partition2(n, parts) == reference_count(n, tuple(sorted(parts, reverse=True)))


@pytest.mark.parametrize('n', range(0, 12))
@pytest.mark.parametrize('limit', [1, 2, 3, 5, 20])
def test_get_partitions(n, limit):
    assert sorted(get_partitions(n, limit)) == sorted(reference_partitions(n, limit))


def test_get_partitions_parts_are_non_increasing():
    assert all(p == sorted(p, reverse=True) for p in get_partitions(10, 10))


@pytest.mark.parametrize('target, elements', [(1, (2,)), (2, (3, 1)), (0, ()), (4, (2, 2, 1))])
def test_count_partitions_edge_cases(target, elements):
    assert count_partitions(target, elements) == reference_multiset_count(target, elements)


@pytest.mark.xfail(
    reason='skipping duplicates drops only one extra copy, so 3+ equal elements overcount',
    strict=True,
)
@given(st.integers(0, 25), st.lists(st.integers(1, 9), max_size=7))
def test_count_partitions(target, elements):
    elements = tuple(sorted(elements, reverse=True))
    assert count_partitions(target, elements) == reference_multiset_count(target, elements)


@pytest.mark.xfail(reason='same IndexError; target 0 gives set() instead of {()}', strict=True)
@given(st.integers(0, 25), st.lists(st.integers(1, 9), max_size=7))
def test_get_partition_tuples_cached(target, elements):
    elements = tuple(sorted(elements, reverse=True))
    found = {tuple(sorted(p)) for p in get_partition_tuples_cached(target, elements)}
    assert len(found) == reference_multiset_count(target, elements)


@pytest.mark.xfail(reason='reaching the target with one element left counts 0', strict=True)
@given(st.integers(1, 40), st.lists(st.integers(1, 12), min_size=1, max_size=7, unique=True))
def test_partitions_partial_cached(target, elements):
    # Subsets of distinct elements that sum to target, with PARTIALS[e] = sum of e and what follows
    elements = sorted(elements, reverse=True)
    pt.PARTIALS.clear()
    pt.PARTIALS.update({e: sum(elements[i:]) for i, e in enumerate(elements)})
    expected = sum(
        1
        for r in range(1, len(elements) + 1)
        for c in combinations(elements, r)
        if sum(c) == target
    )
    assert partitions_partial_cached(target, elements) == expected


# Splitting lists


@given(st.lists(st.integers(), max_size=10), st.lists(st.integers(1, 4), max_size=5))
def test_partition_a_list(elements, sizes):
    if sum(sizes) > len(elements):
        assert partition_a_list(elements, sizes) == []
    else:
        parts = partition_a_list(elements, sizes)
        assert [len(p) for p in parts] == sizes
        assert sum(parts, []) == elements[: sum(sizes)]


# The general Partitions class (unused by solutions)


def test_partitions_class_with_repetition():
    found = Partitions([1, 2], True).partitions(5, printout=False)
    assert sorted(map(sorted, found)) == sorted(map(sorted, reference_partitions_into(5, [1, 2])))


def reference_partitions_into(n, parts):
    if n == 0:
        return [[]]
    return [
        [p, *rest]
        for p in parts
        if p <= n
        for rest in reference_partitions_into(n - p, [q for q in parts if q <= p])
    ]
