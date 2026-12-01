import itertools
import math

import pytest
from hypothesis import given, strategies as st

from eulerlib.iteration import (
    complement,
    differences,
    bisection,
    pad_list,
    powerset,
    product,
    sign,
    subsets,
    sum_aitken,
    windows,
)

small_lists = st.lists(st.integers(-50, 50), max_size=8)


@given(small_lists)
def test_product(values):
    assert product(values) == math.prod(values)


@given(small_lists, st.integers(2, 10**9))
def test_product_mod(values, mod):
    assert product(values, mod=mod) == math.prod(values) % mod


@given(st.lists(st.integers(), max_size=8, unique=True))
def test_subsets(values):
    result = subsets(values)
    assert len(result) == 2 ** len(values)
    assert sorted(map(sorted, result)) == sorted(map(sorted, powerset_reference(values)))


@given(st.lists(st.integers(), max_size=8, unique=True))
def test_powerset(values):
    assert sorted(map(sorted, powerset(values))) == sorted(map(sorted, powerset_reference(values)))


def powerset_reference(values):
    return [list(c) for r in range(len(values) + 1) for c in itertools.combinations(values, r)]


@given(st.text(max_size=20), st.integers(1, 25))
def test_windows(s, length):
    assert windows(s, length) == [s[k : k + length] for k in range(len(s) - length + 1)]


@given(st.lists(st.integers(0, 9), unique=True), st.lists(st.integers(0, 9), unique=True))
def test_complement(a, b):
    assert complement(a, b) == [x for x in b if x not in set(a)]


@given(st.integers(-(10**30), 10**30).filter(lambda x: x != 0))
def test_sign(x):
    assert sign(x) == (1 if x > 0 else -1)


def test_sign_of_zero():
    assert sign(0) == 0


@pytest.mark.parametrize(
    'func, a, b, root',
    [(lambda x: x * x - 2, 0, 2, math.sqrt(2)), (lambda x: x**3 - x - 1, 1, 2, 1.324717957244746)],
)
def test_bisection(func, a, b, root):
    assert abs(bisection(func, a, b, max_iterations=60, tolerance=1e-9) - root) < 1e-8


def test_bisection_returns_none_without_convergence():
    assert bisection(lambda x: x - 0.123456, 0, 1, max_iterations=3, tolerance=1e-12) is None


@given(st.lists(st.integers(), max_size=10))
def test_differences(values):
    expected = [b - a for a, b in itertools.pairwise(values)] if len(values) > 1 else values
    assert differences(values) == expected


@given(st.lists(st.integers(), max_size=6), st.integers(0, 10))
def test_pad_list(values, length):
    assert pad_list(values, length) == [0] * (length - len(values)) + values


def test_sum_aitken_finds_fixed_point_of_cosine():
    fixed_point = sum_aitken(math.cos)
    assert fixed_point is not None
    assert abs(fixed_point - 0.7390851332151607) < 1e-9


def test_sum_aitken_when_first_step_is_exact():
    # A constant map reaches its fixed point on the first pass
    assert sum_aitken(lambda x: 2.0) == 2.0


def test_sum_aitken_without_a_fixed_point():
    # x -> x + 1 makes the denominator 0 on the first pass
    assert sum_aitken(lambda x: x + 1) is None


@pytest.mark.parametrize('x, expected', [(2.5, 1.0), (-0.1, -1.0), (0.0, 0)])
def test_sign_of_floats(x, expected):
    assert sign(x) == expected
