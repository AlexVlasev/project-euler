from math import comb
from decimal import Decimal
from functools import cache
from collections.abc import Iterable

from helpers.iteration import pad_list, product
from math import factorial
from helpers.modular import chinese_rem_coprime
from helpers.utils import integer_digits


def binomial_dec(n: int, k: int) -> Decimal:
    prod = Decimal(1)
    for i in range(1, k + 1):
        prod *= Decimal(n + 1 - i) / i
    return prod


def binomial_term_dec(n: int, k: int, j: int) -> Decimal:
    prod = Decimal(1)
    used_ks = 0
    for i in range(1, k - j + 1):
        if used_ks < k:
            prod *= Decimal(n + 1 - i) / n
            used_ks += 1
        else:
            prod *= Decimal(n + 1 - i) / i
    if used_ks < k:
        for i in range(used_ks + 1, k + 1):
            prod *= Decimal(i) / n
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


def binomial_mod(n: int, ks: Iterable[int], mod: int) -> int:
    prod = mod_fact(n, mod)
    for k in ks:
        # prod //= factorial(k)
        # prod = (prod * pow(mod_fact(k, mod), -1, mod))
        prod = (prod * inv_mod_fact(k, mod)) % mod
    return prod


@cache
def binom_cached(n: int, k: int) -> int:
    if n < 0 and n == k:
        return 1
    if n == 0 and k != 0:
        return 0
    if n > 0 and k < 0:
        return 0
    try:
        return comb(n, k)
    except ValueError:
        print('--', n, k)
        raise ValueError


def binomial(n: int, k: int) -> int:
    if n == 0 and k >= 0:
        return 0
    if n < k:
        return 0
    else:
        if k > n - k:
            return binomial(n, n - k)
        else:
            result = 1
            for i in range(k):
                result *= n - i
            return result // factorial(k)


# @cached
def binomial_mod_from_digits(n: int, k: int, base: int) -> int:
    dig_n = integer_digits(n, base)
    L = len(dig_n)
    dig_k = pad_list(integer_digits(k, base), L)
    for i in range(L):
        if dig_k[i] >= dig_n[i]:
            return 0
    return product((binomial(dig_n[i], dig_k[i]) for i in range(L))) % base


def bin_mod_pqr(n: int, k: int, p: int, q: int, r: int) -> int:
    pairs = [[binomial_mod_from_digits(n, k, x), x] for x in [p, q, r]]
    return chinese_rem_coprime(pairs)
