from itertools import islice

import pytest
from hypothesis import given, strategies as st

from eulerlib.number_theory.factorization import is_prime_trial
from eulerlib.number_theory.primes import (
    fast_prime_pi,
    fast_sum_pi,
    is_prime,
    is_prime2,
    is_prime_cached,
    postponed_sieve,
    prime_pi2,
    sieve,
    sieve_direct,
)

LIMIT = 10_000


def reference_is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % d for d in range(2, int(n**0.5) + 1))


PRIMES = [n for n in range(LIMIT + 1) if reference_is_prime(n)]
PRIME_SET = set(PRIMES)


def primes_up_to(n: int) -> list[int]:
    return [p for p in PRIMES if p <= n]


# Sieves


def test_postponed_sieve_starts_with_small_primes():
    assert list(islice(postponed_sieve(), 10)) == PRIMES[:10]


def test_postponed_sieve_matches_reference():
    assert list(islice(postponed_sieve(), len(PRIMES))) == PRIMES


def test_postponed_sieve_skip2():
    assert list(islice(postponed_sieve(skip2=True), 5)) == PRIMES[1:6]


@pytest.mark.parametrize('limit', [0, 1, 2, 3, 10, 97, 100, 1000, LIMIT])
def test_sieve_with_limit(limit):
    assert list(sieve(limit)) == primes_up_to(limit)


def test_sieve_without_limit_is_unbounded():
    assert list(islice(sieve(), 100)) == PRIMES[:100]


@pytest.mark.parametrize('limit', [0, 1, 2, 3, 10, 97, 100, 1000, LIMIT])
def test_sieve_direct(limit):
    assert sieve_direct(limit) == primes_up_to(limit)


# Primality


@given(st.integers(min_value=-10, max_value=LIMIT))
def test_is_prime_cached(n):
    assert is_prime_cached(n) == reference_is_prime(n)


@given(st.integers(min_value=-10, max_value=LIMIT))
def test_is_prime_trial(n):
    assert is_prime_trial(n) == reference_is_prime(n)


@given(st.integers(min_value=-10, max_value=LIMIT))
def test_is_prime_uses_given_set(n):
    assert is_prime(n, PRIME_SET) == (n in PRIME_SET)


@given(st.integers(min_value=3, max_value=LIMIT).filter(lambda n: n % 2 == 1))
def test_is_prime2_accepts_odd_primes_for_base_2(n):
    # A strong probable-prime test: every prime passes; some composites (pseudoprimes) may too
    if n in PRIME_SET:
        assert is_prime2(n, 2)


@pytest.mark.parametrize('n', [9, 15, 21, 25, 27, 33, 35, 49, 91, 561, 1105])
def test_is_prime2_rejects_small_odd_composites_for_base_2(n):
    assert not is_prime2(n, 2)


# Prime counting


@pytest.mark.parametrize('n', [1, 2, 3, 4, 10, 100, 1000])
def test_prime_pi2(n):
    assert prime_pi2(n) == len(primes_up_to(n))


@pytest.mark.xfail(
    reason='same code as fast_sum_pi: sums the primes instead of counting them', strict=True
)
@pytest.mark.parametrize('n', [2, 3, 4, 10, 100, 1000, LIMIT])
def test_fast_prime_pi(n):
    assert fast_prime_pi(n) == len(primes_up_to(n))


@pytest.mark.parametrize('n', [1, 2, 3, 4, 10, 100, 1000, LIMIT])
def test_fast_sum_pi(n):
    assert fast_sum_pi(n) == sum(primes_up_to(n))
