from fractions import Fraction
from math import gcd

from hypothesis import given, strategies as st

from eulerlib.number_theory.cont_frac import (
    cont_frac_coeffs,
    continued_fraction,
    convergents,
    from_cont_fraction,
)

coeff_lists = st.lists(st.integers(min_value=1, max_value=1000), min_size=1, max_size=30).flatmap(
    lambda tail: st.integers(min_value=-1000, max_value=1000).map(lambda head: [head] + tail[1:])
)


def evaluate(coeffs: list[int]) -> Fraction:
    value = Fraction(coeffs[-1])
    for a in reversed(coeffs[:-1]):
        value = a + 1 / value
    return value


def test_cont_frac_coeffs_examples():
    assert cont_frac_coeffs(415, 93) == [4, 2, 6, 7]
    assert cont_frac_coeffs(93, 415) == [0, 4, 2, 6, 7]
    assert cont_frac_coeffs(7, 1) == [7]
    assert cont_frac_coeffs(0, 5) == [0]
    assert cont_frac_coeffs(5, 0) == []


@given(st.integers(min_value=-(10**12), max_value=10**12), st.integers(1, 10**12))
def test_cont_frac_coeffs_round_trip(p, q):
    coeffs = cont_frac_coeffs(p, q)
    assert all(a > 0 for a in coeffs[1:])
    assert evaluate(coeffs) == Fraction(p, q)


def test_convergents_examples():
    p, q = convergents([4, 2, 6, 7])
    assert p == [0, 1, 4, 9, 58, 415]
    assert q == [1, 0, 1, 2, 13, 93]
    assert convergents([]) == ([0, 1], [1, 0])


@given(coeff_lists)
def test_convergents_match_prefixes(coeffs):
    p, q = convergents(coeffs)
    assert len(p) == len(q) == len(coeffs) + 2
    for k in range(len(coeffs)):
        assert Fraction(p[k + 2], q[k + 2]) == evaluate(coeffs[: k + 1])
        assert gcd(p[k + 2], q[k + 2]) == 1


def test_from_cont_fraction_examples():
    assert from_cont_fraction([4, 2, 6, 7]) == [[4, 1], [9, 2], [58, 13], [415, 93]]
    assert from_cont_fraction([1]) == [[1, 1]]
    assert from_cont_fraction([]) == []


@given(coeff_lists)
def test_from_cont_fraction_matches_convergents(coeffs):
    p, q = convergents(coeffs)
    assert from_cont_fraction(coeffs) == [[n, d] for n, d in zip(p[2:], q[2:])]


def test_continued_fraction_irrational():
    assert continued_fraction(2**0.5, 10) == [1] + [2] * 9
    golden = (1 + 5**0.5) / 2
    assert continued_fraction(golden, 15) == [1] * 15
    assert continued_fraction(3.14159265358979, 5) == [3, 7, 15, 1, 292]


def test_continued_fraction_length_one():
    assert continued_fraction(2.7, 1) == [2]


def test_continued_fraction_rational():
    assert continued_fraction(2.5, 10) == [2, 2]
    assert continued_fraction(4.0, 10) == [4]
    assert continued_fraction(415 / 93 + 0.0, 10)[:4] == [4, 2, 6, 7]
    assert continued_fraction(1.25, 2) == [1, 4]
