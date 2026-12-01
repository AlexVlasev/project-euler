from itertools import product

import pytest
from hypothesis import given, strategies as st

from helpers.utils import (
    count_integer_relations,
    dict_max,
    exp_by_squaring,
    pad_left,
    two_decimals,
)


@pytest.mark.parametrize('coins', [(1,), (1, 2), (1, 2, 5), (2, 5), (3, 7, 11)])
@pytest.mark.parametrize('total', [0, 1, 7, 20, 31])
def test_count_integer_relations(coins, total):
    ranges = [range(total // c + 1) for c in coins]
    expected = sum(1 for xs in product(*ranges) if sum(c * x for c, x in zip(coins, xs)) == total)
    assert count_integer_relations(total, *coins) == expected


@given(st.floats(min_value=0, max_value=10**6, allow_nan=False))
def test_two_decimals_truncates(x):
    assert two_decimals(x) == int(100 * x) / 100


@given(st.text(max_size=5), st.integers(0, 10))
def test_pad_left(s, length):
    assert pad_left(s, length, '*') == s.rjust(length, '*')


# Unused, kept for reference


def test_dict_max():
    assert dict_max({'a': 3, 'b': -1, 'c': 7}) == 7


@given(st.integers(-20, 20), st.integers(0, 64))
def test_exp_by_squaring(x, k):
    assert exp_by_squaring(x, k) == x**k


def test_exp_by_squaring_large():
    assert exp_by_squaring(3, 10**3) == 3 ** (10**3)
