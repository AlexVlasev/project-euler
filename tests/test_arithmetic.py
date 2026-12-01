from math import prod

import pytest
from hypothesis import given, strategies as st

from eulerlib.number_theory.arithmetic import build_factorizations, get_mobius
from eulerlib.number_theory.primes import primorial_prime, sieve_direct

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


@pytest.mark.parametrize('limit', [1, 10, 100, 1000])
def test_get_mobius(limit):
    expected = [(n, reference_mobius(n)) for n in range(1, limit + 1) if reference_mobius(n) != 0]
    assert list(get_mobius(limit, sieve_direct(limit))) == expected


@pytest.mark.xfail(
    reason='verbose progress divides by len(primes) // 100, which is 0 below 100 primes',
    strict=True,
)
def test_get_mobius_verbose_with_few_primes():
    assert list(get_mobius(10, sieve_direct(10), verbose=True))[:3] == [(1, 1), (2, -1), (3, -1)]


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
