from math import isclose, log

import pytest
from hypothesis import given, strategies as st

from eulerlib.number_theory.arithmetic import (
    DivisorTable,
    div_pa,
    divisor_sigma,
    log_sum_divisors,
    num_divisors,
    sum_divisors,
)
from eulerlib.number_theory.factorization import get_factorizations

LIMIT = 2_000
MOD = 1_000_000_007


def reference_sigma(n: int, k: int = 1) -> int:
    return sum(d**k for d in range(1, n + 1) if n % d == 0)


def reference_factorize(n: int) -> dict[int, int]:
    factors, d = {}, 2
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


numbers = st.integers(min_value=1, max_value=LIMIT)
prime_powers = st.tuples(
    st.sampled_from([2, 3, 5, 7, 11, 13, 97]), st.integers(min_value=1, max_value=8)
)
# 2**60 * 3**5 is far beyond 2**53, so anything going through floats loses digits
LARGE_FACTORS = {2: 60, 3: 5}


def large_sigma(k: int = 1) -> int:
    return ((2 ** (61 * k) - 1) // (2**k - 1)) * ((3 ** (6 * k) - 1) // (3**k - 1))


def prime_power_sigma(p: int, a: int) -> int:
    return sum(p**i for i in range(a + 1))


# Prime powers: sigma(p^a) = 1 + p + ... + p^a


@given(prime_powers)
def test_div_pa(pa):
    p, a = pa
    assert div_pa(p, a) == prime_power_sigma(p, a)


# From a factorization


@given(numbers)
def test_num_divisors(n):
    assert num_divisors(reference_factorize(n)) == reference_sigma(n, 0)


@given(numbers)
def test_num_divisors_mod(n):
    assert num_divisors(reference_factorize(n), mod=7) == reference_sigma(n, 0) % 7


@pytest.mark.parametrize('k', [0, 1, 2, 3])
@given(numbers)
def test_sum_divisors(k, n):
    assert sum_divisors(reference_factorize(n), k=k) == reference_sigma(n, k)


@pytest.mark.parametrize('k', [0, 1, 2, 3])
@given(numbers)
def test_sum_divisors_mod(k, n):
    assert sum_divisors(reference_factorize(n), k=k, mod=MOD) == reference_sigma(n, k) % MOD


@pytest.mark.parametrize('k', [1, 2])
def test_sum_divisors_large(k):
    assert sum_divisors(LARGE_FACTORS, k=k) == large_sigma(k)
    assert sum_divisors(LARGE_FACTORS, k=k, mod=MOD) == large_sigma(k) % MOD


def test_sum_divisors_of_one():
    assert sum_divisors({}) == 1
    assert num_divisors({}) == 1


@given(numbers)
def test_log_sum_divisors(n):
    assert isclose(log_sum_divisors(reference_factorize(n)), log(reference_sigma(n)), abs_tol=1e-9)


def test_log_sum_divisors_large():
    assert isclose(log_sum_divisors(LARGE_FACTORS), log(large_sigma()), rel_tol=1e-12)


# Table-backed lookups


def test_divisor_table():
    table = DivisorTable(get_factorizations(LIMIT + 1))
    assert all(table.num_divisors(n) == reference_sigma(n, 0) for n in range(1, LIMIT + 1))
    assert all(table.sum_divisors(n) == reference_sigma(n) for n in range(1, LIMIT + 1))


def test_divisor_tables_are_independent():
    small, large = DivisorTable(get_factorizations(11)), DivisorTable(get_factorizations(101))
    assert small.sum_divisors(10) == large.sum_divisors(10) == 18
    with pytest.raises(IndexError):
        small.sum_divisors(100)
    assert large.sum_divisors(100) == 217


# Unused, kept for reference


@pytest.mark.parametrize('k', [0, 1, 2])
@given(numbers)
def test_divisor_sigma(k, n):
    assert divisor_sigma(n, k) == reference_sigma(n, k)


def test_divisor_sigma_large():
    assert divisor_sigma(2**60 * 3**5, 1) == large_sigma()
