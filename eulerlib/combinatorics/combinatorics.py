from collections.abc import Iterable
from decimal import Decimal
from functools import cache
from math import comb

from eulerlib.numbers.digits import integer_digits
from eulerlib.iteration import pad_list, product
from eulerlib.number_theory.modular import chinese_rem_coprime


def binomial(n: int, k: int) -> int:
    """
    The binomial coefficient C(n, k), which is 0 when k is outside 0..n.
    """
    if k < 0 or k > n:
        return 0
    return comb(n, k)


@cache
def binomial_cached(n: int, k: int) -> int:
    return binomial(n, k)


def binomial_dec(n: int, k: int) -> Decimal:
    prod = Decimal(1)
    for i in range(1, k + 1):
        prod *= Decimal(n + 1 - i) / i
    return prod


@cache
def mod_fact(number: int, mod: int) -> int:
    prod = 1
    for k in range(1, number + 1):
        prod = (prod * k) % mod
    return prod


@cache
def inv_mod_fact(k: int, mod: int) -> int:
    return pow(mod_fact(k, mod), -1, mod)


def multinomial_mod(n: int, ks: Iterable[int], mod: int) -> int:
    prod = mod_fact(n, mod)
    for k in ks:
        # prod //= factorial(k)
        # prod = (prod * pow(mod_fact(k, mod), -1, mod))
        prod = (prod * inv_mod_fact(k, mod)) % mod
    return prod


def binomial_mod_from_digits(n: int, k: int, base: int) -> int:
    """
    C(n, k) mod a prime base, via the base-p digits of n and k (Lucas's theorem).
    """
    if k < 0 or k > n:
        return 0
    dig_n = integer_digits(n, base)
    L = len(dig_n)
    dig_k = pad_list(integer_digits(k, base), L)
    for i in range(L):
        if dig_k[i] > dig_n[i]:
            return 0
    return product((binomial(dig_n[i], dig_k[i]) for i in range(L))) % base


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================


def bin_mod_pqr(n: int, k: int, p: int, q: int, r: int) -> int:
    pairs = [[binomial_mod_from_digits(n, k, x), x] for x in [p, q, r]]
    return chinese_rem_coprime(pairs)
