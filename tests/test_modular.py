from math import gcd, prod

import pytest
from hypothesis import assume, given, strategies as st

from eulerlib.errors import InvalidArgumentError
from eulerlib.number_theory.modular import (
    chinese_rem_coprime,
    divides,
    gcd_extended,
    gen_pell_solutions,
    mod_inverse,
    mult_order,
    mult_order_1,
    primitive_root,
)
from eulerlib.number_theory.primes import sieve_direct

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
    result = gcd_extended(a, b)
    assert isinstance(result, tuple) and len(result) == 5
    s, t, _, _, g = result
    assert abs(g) == gcd(a, b)
    assert a * s + b * t == g
    assert gcd_extended(a, b, output='coeffs') == (s, t)
    assert gcd_extended(a, b, output='gcd') == g


@given(st.lists(st.sampled_from(PRIMES[:30]), min_size=1, max_size=4, unique=True), st.data())
def test_chinese_rem_coprime(moduli, data):
    residues = [data.draw(st.integers(min_value=0, max_value=q - 1)) for q in moduli]
    x = chinese_rem_coprime(list(zip(residues, moduli)))
    assert 0 <= x < prod(moduli)
    assert all(x % q == r for r, q in zip(residues, moduli))


@pytest.mark.parametrize('p', PRIMES[:100])
def test_primitive_root_is_the_smallest(p):
    g = primitive_root(p)
    assert g is not None
    assert multiplicative_order(g, p) == p - 1
    assert all(multiplicative_order(x, p) < p - 1 for x in range(1, g))


@pytest.mark.parametrize('p', PRIMES[:100:10])
def test_primitive_root_with_prime_list(p):
    assert primitive_root(p, gen_primes=False, prime_list=PRIMES) == primitive_root(p)


@pytest.mark.parametrize(
    'n, fundamental', [(2, (3, 2)), (3, (2, 1)), (7, (8, 3)), (61, (1766319049, 226153980))]
)
def test_gen_pell_solutions(n, fundamental):
    x1, y1 = fundamental
    solutions = gen_pell_solutions(x1, y1, n, 10)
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


@given(st.integers(min_value=2, max_value=2000), st.integers(min_value=1, max_value=2000))
def test_mult_order_matches_reference(m, x):
    assume(gcd(x, m) == 1)
    assert mult_order(x, m) == multiplicative_order(x, m)


def test_mult_order_examples():
    assert mult_order(37, 1000) == 100
    assert mult_order(2, 10**20 - 1) == 3748806900
    assert mult_order(17, 10**20 - 1) == 1499522760
    assert mult_order(10, 9 * 41) == 5
    assert mult_order(5, 1) == 1


@pytest.mark.parametrize('num, mod', [(6, 9), (0, 5), (2, 0)])
def test_mult_order_not_coprime(num, mod):
    with pytest.raises(InvalidArgumentError):
        mult_order(num, mod)


@given(st.sampled_from(PRIMES[:200]), st.integers(min_value=1, max_value=4), st.integers(1, 10**6))
def test_mult_order_1_prime_power(p, e, x):
    assume(x % p != 0 and p**e <= 10**5)
    assert mult_order_1(x, (p, e)) == multiplicative_order(x, p**e)


def test_mult_order_1_not_coprime():
    assert mult_order_1(6, (3, 2)) == -1


@given(
    st.integers(min_value=-(10**12), max_value=10**12), st.integers(min_value=1, max_value=10**12)
)
def test_mod_inverse_matches_pow(n, m):
    if gcd(n, m) == 1:
        inv = mod_inverse(n, m)
        assert inv is not None and 0 <= inv < m
        assert n * inv % m == 1 % m
    else:
        assert mod_inverse(n, m) is None


def test_mod_inverse_examples():
    assert mod_inverse(3, 7) == 5
    assert mod_inverse(10, 17) == 12
    assert mod_inverse(-1, 3) == 2
    assert mod_inverse(1, 1) == 0
    assert mod_inverse(6, 9) is None
    assert mod_inverse(-2, 2) is None
    assert mod_inverse(0, 5) is None
