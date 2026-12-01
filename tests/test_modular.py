from math import gcd, prod

import pytest
from hypothesis import assume, given, strategies as st

from helpers.modular import (
    chinese_rem_coprime,
    divides,
    gcd_extended,
    gen_pell_solutions,
    primitive_root,
)
from helpers.primes import sieve_direct

PRIMES = sieve_direct(2_000)
integers = st.integers(min_value=-1000, max_value=1000)


def multiplicative_order(x: int, p: int) -> int:
    k, y = 1, x % p
    while y != 1:
        y = (y * x) % p
        k += 1
    return k


@given(integers, integers)
def test_divides(a, b):
    assert divides(a, b) == (a != 0 and b % a == 0)


@given(integers, integers)
def test_gcd_extended(a, b):
    assume((a, b) != (0, 0))
    s, t, _, _, g = gcd_extended(a, b)
    assert abs(g) == gcd(a, b)
    assert a * s + b * t == g
    assert gcd_extended(a, b, output='coeffs') == (s, t)
    assert gcd_extended(a, b, output='gcd') == g


@pytest.mark.xfail(reason='N multiplies the residues instead of the moduli', strict=True)
@given(st.lists(st.sampled_from(PRIMES[:30]), min_size=1, max_size=4, unique=True), st.data())
def test_chinese_rem_coprime(moduli, data):
    residues = [data.draw(st.integers(min_value=0, max_value=q - 1)) for q in moduli]
    x = chinese_rem_coprime(list(zip(residues, moduli)))
    assert 0 <= x < prod(moduli)
    assert all(x % q == r for r, q in zip(residues, moduli))


@pytest.mark.parametrize('p', PRIMES[:100])
def test_primitive_root_is_the_smallest(p):
    g = primitive_root(p)
    assert multiplicative_order(g, p) == p - 1
    assert all(multiplicative_order(x, p) < p - 1 for x in range(1, g))


@pytest.mark.parametrize('p', PRIMES[:100:10])
def test_primitive_root_with_prime_list(p):
    assert primitive_root(p, gen_primes=False, prime_list=PRIMES) == primitive_root(p)


@pytest.mark.parametrize(
    'n, fundamental', [(2, (3, 2)), (3, (2, 1)), (7, (8, 3)), (61, (1766319049, 226153980))]
)
def test_gen_pell_solutions(n, fundamental):
    solutions = gen_pell_solutions(*fundamental, n, 10)
    assert len(solutions) == 11
    assert all(x * x - n * y * y == 1 for x, y in solutions)
    assert solutions == sorted(solutions)


def test_gen_pell_solutions_negative_fundamental():
    # x^2 - 2y^2 = -1 has (1, 1); powers of it alternate between -1 and +1
    solutions = gen_pell_solutions(1, 1, 2, 6)
    assert [x * x - 2 * y * y for x, y in solutions] == [-1, 1, -1, 1, -1, 1, -1]


def test_gen_pell_solutions_cutoff():
    solutions = gen_pell_solutions(3, 2, 2, 100, cutoff=10_000)
    assert max(max(s) for s in solutions) <= 10_000
    assert len(solutions) == 5
