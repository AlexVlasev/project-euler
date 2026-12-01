from math import isclose, log, prod

import pytest
from hypothesis import given, strategies as st

from eulerlib.number_theory.arithmetic import Factorization, build_factorizations
from eulerlib.number_theory.factorization import (
    combine_factorizations,
    div_power,
    factorize,
    factorize_factorial,
    from_factorization_dict,
    get_divisors,
    get_factorizations,
    get_factorizations_cached,
    power_in_factorial,
    radical,
)
from eulerlib.number_theory.primes import sieve_direct

LIMIT = 5_000
PRIMES = sieve_direct(LIMIT)
# Primes above 2**53 / 3, so products with them can't survive a round trip through floats
BIG_P, BIG_Q = 1_000_000_007, 998_244_353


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


def reference_valuation(n: int, p: int) -> int:
    power = 0
    while n % p == 0:
        n //= p
        power += 1
    return power


def reference_power_in_factorial(n: int, p: int) -> int:
    power, pk = 0, p
    while pk <= n:
        power += n // pk
        pk *= p
    return power


numbers = st.integers(min_value=2, max_value=LIMIT)


# Factorizing single numbers


@given(numbers)
def test_factorize(n):
    assert factorize(n, PRIMES) == reference_factorize(n)


def test_factorize_large_number():
    n = 3 * BIG_P * BIG_Q
    assert factorize(n, [3, BIG_Q, BIG_P]) == {3: 1, BIG_Q: 1, BIG_P: 1}


@given(numbers)
def test_factorize_default_primes(n):
    assert factorize(n) == reference_factorize(n)


@pytest.mark.parametrize('n', [1, 2, 4, 17, 34, 97 * 97, 2 * 3 * 5 * 7 * 11 * 13])
def test_factorize_edge_cases(n):
    assert factorize(n, PRIMES) == reference_factorize(n)


def test_factorize_cached():
    first = factorize(360, PRIMES, cached=True)
    assert first == {2: 3, 3: 2, 5: 1}
    assert factorize(360, cached=True) is first


def test_factorize_needs_primes_up_to_sqrt():
    with pytest.raises(ValueError):
        factorize(101 * 103, [2, 3, 5, 7])


@given(numbers)
def test_radical(n):
    assert radical(n) == prod(reference_factorize(n))


# Valuations and factorials


@pytest.mark.parametrize('p', [2, 3, 5, 7])
@given(st.integers(min_value=1, max_value=LIMIT))
def test_div_power(p, n):
    assert div_power(n, p) == reference_valuation(n, p)


@pytest.mark.parametrize('p', [2, 3, 5, 7, 97])
@given(st.integers(min_value=0, max_value=LIMIT))
def test_power_in_factorial(p, n):
    assert power_in_factorial(n, p) == reference_power_in_factorial(n, p)


@pytest.mark.parametrize('p', [2, 3, 7])
def test_power_in_factorial_large_n(p):
    n = 10**20 + 1
    assert power_in_factorial(n, p) == reference_power_in_factorial(n, p)


@pytest.mark.parametrize('n', [0, 1, 2, 5, 10, 50, 100])
def test_factorize_factorial(n):
    expected = reference_factorize(prod(range(1, n + 1))) if n > 1 else {}
    assert factorize_factorial(n, PRIMES) == expected


# Building and combining factorizations


@given(st.dictionaries(st.sampled_from(PRIMES[:20]), st.integers(min_value=1, max_value=5)))
def test_from_factorization_dict(factors):
    assert from_factorization_dict(factors) == prod(p**a for p, a in factors.items())


@given(numbers, numbers)
def test_combine_factorizations_of_dicts(m, n):
    combined = combine_factorizations(reference_factorize(m), reference_factorize(n))
    assert dict(combined) == reference_factorize(m * n)


@given(numbers, numbers)
def test_combine_factorizations(m, n):
    combined = combine_factorizations(
        list(reference_factorize(m).items()), list(reference_factorize(n).items())
    )
    assert dict(combined) == reference_factorize(m * n)


@pytest.mark.parametrize('limit', [2, 10, 100, LIMIT])
def test_get_factorizations(limit):
    facts = get_factorizations(limit, PRIMES)
    assert len(facts) == limit
    assert facts[0] == {} and facts[1] == {}
    assert all(facts[n] == reference_factorize(n) for n in range(2, limit))


@pytest.mark.parametrize('limit', [2, 10, 100, LIMIT])
def test_get_factorizations_default_primes(limit):
    facts = get_factorizations(limit)
    assert len(facts) == limit
    assert all(facts[n] == reference_factorize(n) for n in range(2, limit))


def test_build_factorizations():
    facts = build_factorizations(200, sieve_direct(200))
    assert set(facts) == set(range(2, 201))
    assert all(facts[n].factors == reference_factorize(n) for n in facts)


# The Factorization class

factorizations = numbers.map(lambda n: (n, Factorization(reference_factorize(n))))


@given(factorizations, factorizations)
def test_factorization_mul(a, b):
    (m, fm), (n, fn) = a, b
    assert (fm * fn).to_product() == m * n


@given(numbers, numbers)
def test_factorization_truediv(m, n):
    fmn, fn = Factorization(reference_factorize(m * n)), Factorization(reference_factorize(n))
    assert (fmn / fn).to_product() == m


@given(factorizations, st.integers(min_value=0, max_value=5))
def test_factorization_pow(a, k):
    n, fn = a
    assert (fn**k).to_product() == n**k


@given(factorizations)
def test_factorization_operations_leave_operands_unchanged(a):
    n, fn = a
    _ = fn * fn, fn / fn, fn**3
    assert fn.to_product() == n


@given(factorizations)
def test_factorization_square_free(a):
    n, fn = a
    assert fn.square_free() == all(power == 1 for power in reference_factorize(n).values())


@given(factorizations)
def test_factorization_phi(a):
    n, fn = a
    assert fn.phi() == sum(1 for k in range(1, n + 1) if all(k % p for p in reference_factorize(n)))


@given(factorizations)
def test_factorization_num_divisors(a):
    n, fn = a
    assert fn.num_divisors() == sum(1 for d in range(1, n + 1) if n % d == 0)


@given(factorizations)
def test_factorization_sum_divisors(a):
    n, fn = a
    assert fn.sum_divisors() == sum(d for d in range(1, n + 1) if n % d == 0)


@given(factorizations, st.integers(min_value=0, max_value=3))
def test_factorization_sum_divisors_k(a, k):
    n, fn = a
    assert fn.sum_divisors(k=k) == sum(d**k for d in range(1, n + 1) if n % d == 0)


@given(factorizations)
def test_factorization_log_sum_divisors(a):
    n, fn = a
    expected = log(sum(d for d in range(1, n + 1) if n % d == 0))
    assert isclose(fn.log_sum_divisors(), expected, abs_tol=1e-9)


@given(factorizations)
def test_factorization_sum_divisors_mod(a):
    n, fn = a
    mod = 1_000_000_007
    assert fn.sum_divisors(mod=mod) == sum(d for d in range(1, n + 1) if n % d == 0) % mod


# Divisors and multiplicative partitions


@given(numbers)
def test_get_divisors(n):
    divisors = sorted(from_factorization_dict(d) for d in get_divisors(reference_factorize(n)))
    assert divisors == [d for d in range(1, n + 1) if n % d == 0]


def reference_multiplicative_partitions(n: int, smallest: int = 2) -> set[tuple[int, ...]]:
    found = {(n,)}
    for d in range(smallest, int(n**0.5) + 1):
        if n % d == 0:
            found |= {(d, *rest) for rest in reference_multiplicative_partitions(n // d, d)}
    return found


@pytest.mark.parametrize('n', [2, 4, 12, 24, 30, 36, 64, 360])
def test_get_factorizations_cached(n):
    assert get_factorizations_cached(reference_factorize(n)) == reference_multiplicative_partitions(
        n
    )
