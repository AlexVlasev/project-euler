from collections import Counter
from itertools import permutations

from hypothesis import given, strategies as st

from eulerlib.combinatorics.permutations import (
    get_permutations,
    get_unique_perms,
    permutations_basic,
)

small_lists = st.lists(st.integers(min_value=0, max_value=3), min_size=1, max_size=6)


@given(small_lists)
def test_get_unique_perms(elements):
    perms = get_unique_perms(elements)
    assert len(perms) == len(set(perms))
    assert set(perms) == set(permutations(elements))


def test_get_unique_perms_examples():
    assert sorted(get_unique_perms([1, 1, 2])) == [(1, 1, 2), (1, 2, 1), (2, 1, 1)]
    assert get_unique_perms([]) == [()]


@given(st.text(alphabet='abc0123', min_size=2, max_size=6))
def test_permutations_basic_matches_itertools(chars):
    assert Counter(permutations_basic(chars)) == Counter(''.join(p) for p in permutations(chars))


def test_permutations_basic_examples():
    assert sorted(permutations_basic('abc')) == ['abc', 'acb', 'bac', 'bca', 'cab', 'cba']
    assert len(permutations_basic('0123456')) == 5040


def test_permutations_basic_single_char():
    assert permutations_basic('a') == ['a']


def test_permutations_basic_empty():
    assert permutations_basic('') == ['']


@given(small_lists, st.integers(min_value=0, max_value=7))
def test_get_permutations_matches_itertools(elements, n):
    perms = get_permutations(elements, n)
    assert Counter(perms) == Counter(permutations(elements, n))


@given(small_lists, st.integers(min_value=1, max_value=6))
def test_get_permutations_unique(elements, n):
    perms = get_permutations(elements, n, option='unique')
    assert len(perms) == len(set(perms))
    assert set(perms) == set(permutations(elements, n))


def test_get_permutations_list_style():
    perms = get_permutations([1, 2, 3], 2, style='list')
    assert sorted(perms) == [[1, 2], [1, 3], [2, 1], [2, 3], [3, 1], [3, 2]]
    assert all(isinstance(p, list) for p in perms)


def test_get_permutations_examples():
    assert get_permutations([1, 2], 0) == [()]
    assert get_permutations([1, 2], 0, style='list') == [[]]
    assert get_permutations([1, 2], 3) == []
    assert len(get_permutations(list(range(1, 10)), 5)) == 15120
