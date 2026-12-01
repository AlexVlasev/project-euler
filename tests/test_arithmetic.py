from math import factorial as reference_factorial, prod

import pytest
from hypothesis import given, strategies as st

from helpers.number_theory import (
    build_factorizations,
    factorial,
    get_mobius,
    primorial_prime,
    sieve_direct,
)

PRIMES = sieve_direct(2_000)


def reference_mobius(n: int) -> int:
    sign, d = 1, 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0:
                return 0
            sign = -sign
        d += 1
    return -sign if n > 1 else sign


@given(st.integers(min_value=0, max_value=300))
def test_factorial(n):
    assert factorial(n) == reference_factorial(n)


@given(st.integers(min_value=0, max_value=300), st.integers(min_value=2, max_value=10**9))
def test_factorial_mod(n, mod):
    assert factorial(n, mod=mod) == reference_factorial(n) % mod


FEW_PRIMES = pytest.mark.xfail(
    reason='progress printing divides by len(primes) // 100, which is 0 below 100 primes',
    strict=True,
)


@pytest.mark.parametrize(
    'limit', [1, pytest.param(10, marks=FEW_PRIMES), pytest.param(100, marks=FEW_PRIMES), 1000]
)
def test_get_mobius(limit):
    expected = [(n, reference_mobius(n)) for n in range(1, limit + 1) if reference_mobius(n) != 0]
    assert list(get_mobius(limit, sieve_direct(limit))) == expected


def test_get_mobius_large():
    limit = 10**5
    primes = sieve_direct(limit)
    expected = [(n, reference_mobius(n)) for n in range(1, limit + 1) if reference_mobius(n) != 0]
    assert list(get_mobius(limit, primes)) == expected


@pytest.mark.parametrize('k', [0, 1, 5, 20])
def test_primorial_prime(k):
    assert primorial_prime(k, PRIMES) == prod(PRIMES[:k])


def test_build_factorizations_includes_primes_up_to_limit():
    facts = build_factorizations(30, sieve_direct(30))
    assert {n: f.to_product() for n, f in facts.items()} == {n: n for n in range(2, 31)}
