from math import gcd, isclose, log

import pytest
from hypothesis import given, strategies as st

from eulerlib.number_theory.arithmetic import (
    Factorization,
    coprimes,
    euler_phi,
    euler_phi2,
    euler_phi_naive,
    log_euler_phi,
)
from eulerlib.number_theory.factorization import factorize
from eulerlib.number_theory.primes import sieve_direct

LIMIT = 2_000
PRIMES = sieve_direct(LIMIT)


def reference_coprimes(n: int) -> list[int]:
    return [k for k in range(1, n + 1) if gcd(n, k) == 1]


def reference_phi(n: int) -> int:
    return len(reference_coprimes(n))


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
# 2**60 * 3**5 is far beyond 2**53, so anything going through floats loses digits
LARGE = 2**60 * 3**5
LARGE_PHI = 2**59 * 2 * 3**4


@given(numbers)
def test_euler_phi(n):
    assert euler_phi(reference_factorize(n)) == reference_phi(n)


@given(numbers)
def test_euler_phi_mod(n):
    assert euler_phi(reference_factorize(n), mod=97) == reference_phi(n) % 97


@given(numbers)
def test_euler_phi_of_factorize(n):
    assert euler_phi(factorize(n, PRIMES)) == reference_phi(n)


def test_euler_phi_large():
    assert euler_phi({2: 60, 3: 5}) == LARGE_PHI
    assert euler_phi({2: 60, 3: 5}, mod=10**9 + 7) == LARGE_PHI % (10**9 + 7)


@given(numbers)
def test_log_euler_phi(n):
    assert isclose(log_euler_phi(reference_factorize(n)), log(reference_phi(n)), abs_tol=1e-9)


@given(numbers)
def test_euler_phi2(n):
    assert isclose(euler_phi2(n), reference_phi(n), rel_tol=1e-12)


@given(numbers)
def test_euler_phi_naive(n):
    assert euler_phi_naive(n) == reference_phi(n)


@given(numbers)
def test_factorization_phi(n):
    fn = Factorization(reference_factorize(n))
    assert fn.phi() == reference_phi(n)
    assert fn.phi(mod=97) == reference_phi(n) % 97
    assert isclose(fn.log_phi(), log(reference_phi(n)), abs_tol=1e-9)


@given(numbers)
def test_coprimes(n):
    # coprimes(n) lists k < n; for n = 1 that leaves out k = 1, which is coprime to 1
    assert coprimes(n) == [k for k in reference_coprimes(n) if k < n]


@given(numbers, st.integers(min_value=0, max_value=LIMIT))
def test_coprimes_cutoff(n, cutoff):
    expected = [k for k in reference_coprimes(n) if k < n and (cutoff == 0 or k < cutoff)]
    assert coprimes(n, cutoff=cutoff) == expected


@pytest.mark.parametrize('n', [0, -1, -12])
def test_euler_phi_naive_non_positive(n):
    assert euler_phi_naive(n) == 0
