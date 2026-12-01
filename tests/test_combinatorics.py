from decimal import Decimal, localcontext
from math import comb, factorial, prod

import pytest
from hypothesis import given, strategies as st

from eulerlib.combinatorics.combinatorics import (
    bin_mod_pqr,
    binomial,
    binomial_cached,
    binomial_dec,
    binomial_mod_from_digits,
    inv_mod_fact,
    mod_fact,
    multinomial_mod,
)

MOD = 1_000_000_007
nk = st.integers(0, 60).flatmap(lambda n: st.tuples(st.just(n), st.integers(0, n)))


@given(nk)
def test_binomial(pair):
    n, k = pair
    assert binomial(n, k) == comb(n, k)


@pytest.mark.parametrize('n, k', [(3, 5), (0, 2)])
def test_binomial_k_above_n(n, k):
    assert binomial(n, k) == 0


@given(nk)
def test_binomial_cached(pair):
    n, k = pair
    assert binomial_cached(n, k) == comb(n, k)


@pytest.mark.parametrize('n, k', [(3, 5), (3, -1), (0, 2), (-2, 1)])
def test_binomial_out_of_range(n, k):
    assert binomial(n, k) == 0
    assert binomial_cached(n, k) == 0


@given(nk)
def test_binomial_dec(pair):
    n, k = pair
    with localcontext() as ctx:
        ctx.prec = 60
        assert round(binomial_dec(n, k)) == comb(n, k)


@given(st.integers(0, 200), st.integers(2, 10**9))
def test_mod_fact(n, mod):
    assert mod_fact(n, mod) == factorial(n) % mod


@given(st.integers(0, 200))
def test_inv_mod_fact(n):
    assert inv_mod_fact(n, MOD) * factorial(n) % MOD == 1


@given(st.lists(st.integers(0, 15), min_size=1, max_size=4))
def test_multinomial_mod(ks):
    n = sum(ks)
    multinomial = factorial(n) // prod(factorial(k) for k in ks)
    assert multinomial_mod(n, ks, MOD) == multinomial % MOD


@pytest.mark.parametrize('p', [2, 3, 5, 7, 13])
@given(st.data())
def test_binomial_mod_from_digits(p, data):
    n = data.draw(st.integers(0, 20_000))  # comb(n, k) itself gets slow beyond this
    k = data.draw(st.integers(0, n))
    assert binomial_mod_from_digits(n, k, p) == comb(n, k) % p


@pytest.mark.parametrize(
    'n, k, p',
    [
        (3, 4, 5),
        (4, 30, 5),
        (0, 7, 2),
    ],
)
def test_binomial_mod_from_digits_k_above_n(n, k, p):
    assert binomial_mod_from_digits(n, k, p) == 0


@pytest.mark.xfail(reason='chinese_rem_coprime multiplies the residues', strict=True)
@given(st.data())
def test_bin_mod_pqr(data):
    p, q, r = 3, 5, 7
    n = data.draw(st.integers(0, 10**4))
    k = data.draw(st.integers(0, n))
    assert bin_mod_pqr(n, k, p, q, r) == comb(n, k) % (p * q * r)
