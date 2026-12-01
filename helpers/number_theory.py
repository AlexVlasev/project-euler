from __future__ import annotations

from math import isqrt, sqrt, log
from functools import cache
import itertools
from itertools import count

from typing import Callable
from collections.abc import Iterable, Sequence, Generator

import numpy as np
from pyprimesieve import primes
from sortedcontainers.sortedlist import SortedList

from helpers.iteration import product
from helpers.multiplicative_order import gcd, mod_inverse

FACTOR_CACHE = dict()
SMALL_P = {2, 3, 5, 7, 11, 13, 17, 19}
CACHE = dict()

FactorDict = dict[int, int]
FactorList = list[tuple[int, int]]


def factorize(
    number: int, prime_numbers: Iterable[int] | None = None, cached: bool = False
) -> FactorDict:
    """
    Factorize a number via trial division by the primes up to its square root.
    The optional prime numbers must reach sqrt(number); by default they are generated.
    """
    if cached and number in FACTOR_CACHE:
        return FACTOR_CACHE[number]
    if number == 1:
        return dict()

    num = number
    factors = dict()
    root = isqrt(number)
    # Generated primes always reach sqrt(number); a given list has to be checked
    covered = prime_numbers is None
    prime = 1
    for prime in prime_numbers if prime_numbers is not None else sieve(root):
        if prime > root:
            covered = True
            break
        while num % prime == 0:
            factors[prime] = factors.get(prime, 0) + 1
            num //= prime
        if num == 1:
            break

    # What remains after dividing out the primes up to sqrt(number) is 1 or a prime
    if num > 1:
        if not covered and prime * prime < num:
            raise ValueError(f'prime_numbers must reach sqrt({number}) to factorize it')
        factors[num] = factors.get(num, 0) + 1

    if cached:
        FACTOR_CACHE[number] = factors
    return factors


def primorial(limit: int) -> int:
    """
    Get the primorial product (i.e. 2 * 3 * 5 * 7 * 11 ...) up to a limit.
    """
    return product(primes(limit))


def primorial_prime(k: int, prime_numbers: Sequence[int]) -> int:
    """
    Get the primorial product of the first k primes.
    """
    return product(prime_numbers[:k])


@cache
def is_prime_cached(number: int) -> bool:
    if number in SMALL_P:
        return True
    if number <= 20:
        return False
    if number % 2 == 0:
        return False

    limit = int(sqrt(number)) + 1
    for k in range(3, limit, 2):
        if number % k == 0:
            return False
    return True


def postponed_sieve(skip2: bool = False, cutoff: int = 0) -> Generator[int]:
    # Alex Martelli, ActiveState Recipe 2002
    if not skip2:
        yield 2
    yield 3
    yield 5
    yield 7

    sieve = {}
    ps = postponed_sieve()  # a separate base Primes Supply:
    p = next(ps) and next(ps)  # (3) a Prime to add to dict

    q = p * p  # (9) its square
    for c in count(9, 2):  # the Candidate
        if c in sieve:  # c's a multiple of some base prime
            s = sieve.pop(c)  # i.e. a composite ; or
        elif c < q:
            yield c
            continue
        else:  # (c==q):       # or the next base prime's square:
            s = count(q + 2 * p, 2 * p)  # (9+6, by 6 : 15,21,27,33,...)
            p = next(ps)  # (5)
            q = p * p  # (25)

        for m in s:  # the next multiple
            if m not in sieve:  # no duplicates
                break

        sieve[m] = s  # original test entry: ideone.com/WFv4f


def sieve(limit: int | None = None) -> Generator[int]:
    for prime in postponed_sieve():
        if limit is not None and prime > limit:
            return
        yield prime


def get_factorizations(limit: int, prime_numbers: Iterable[int] | None = None) -> list[FactorDict]:
    """
    Factorize every integer below limit, given an optional list of prime numbers.
    """
    _primes = prime_numbers if prime_numbers else sieve(limit)
    factorizations = [dict() for _ in range(limit)]
    for p in _primes:
        multiplied = 1
        power = 0
        while multiplied < limit:
            multiplied *= p
            current = multiplied
            power += 1
            while current < limit:
                factorizations[current][p] = power
                current += multiplied
    return factorizations


def from_factorization_dict(factorization: FactorDict) -> int:
    prod = 1
    for p, a in factorization.items():
        prod *= pow(p, a)
    return prod


class Factorization:
    """
    Perform multiplicative operations on numbers given their factorizations
    """

    def __init__(self, factors: FactorDict):
        self._factors = factors

    @property
    def factors(self):
        return {p: power for p, power in self._factors.items()}

    def __pow__(self, exponent: int) -> Factorization:
        factors = self.factors
        for p in factors.keys():
            factors[p] *= exponent
        return Factorization(factors)

    def __mul__(self, other: Factorization) -> Factorization:
        factors = self.factors
        for p, power in other.factors.items():
            if p not in factors:
                factors[p] = 0
            factors[p] += power
        return Factorization(factors)

    def __truediv__(self, other: Factorization) -> Factorization:
        factors = self.factors
        for p, power in other.factors.items():
            if p not in factors:
                factors[p] = 0
            factors[p] -= power
        return Factorization(factors)

    def num_divisors(self, mod: int | None = None) -> int:
        return num_divisors(self._factors, mod=mod)

    def sum_divisors(self, k: int = 1, mod: int | None = None) -> int:
        return sum_divisors(self._factors, k=k, mod=mod)

    def log_sum_divisors(self) -> float:
        return log_sum_divisors(self._factors)

    def to_product(self) -> int:
        return product(p**power for p, power in self.factors.items())

    def square_free(self) -> bool:
        for power in self.factors.values():
            if power > 1:
                return False
        return True

    def phi(self, mod: int | None = None) -> int:
        return euler_phi(self._factors, mod=mod)

    def log_phi(self) -> float:
        return log_euler_phi(self._factors)

    def __str__(self):
        return str(self.factors)


def build_factorizations(limit, primes: list[int]) -> dict[int, Factorization]:
    factorizations = {p: Factorization({p: 1}) for p in primes if p < limit}
    temp = factorizations
    count = 0
    while True:
        new_facts = dict()
        for n, f in temp.items():
            for p in primes:
                new_n = n * p
                if new_n > limit:
                    break
                if new_n in factorizations:
                    continue
                fp = Factorization({p: 1})
                new_f = f * fp
                new_facts[new_n] = new_f
        factorizations.update(new_facts)
        temp = new_facts
        count += 1
        print(f'Factorization Step: {count:03d} -- Num newbers: {len(new_facts):,}')
        if not new_facts:
            break
    return factorizations


def power_in_factorial(n: int, prime: int) -> int:
    """
    Obtain the power of a prime that divides n factorial (n!).
    The algorithm uses repeated division by ever increasing powers of p.
    It stops when the current iteration is less than the prime p.
    """
    divided = n
    power = 0
    while divided >= prime:
        divided //= prime
        power += divided
    return power


def factorize_factorial(n, prime_numbers: Sequence[int] | None = None) -> FactorDict:
    """
    Obtain the prime factorization of n factorial (n!) given an optional
    list of prime numbers.
    """
    factors = dict()
    primes_in_n = prime_numbers
    if not primes_in_n:
        primes_in_n = primes(n + 1)

    half = n // 2 + 1
    for prime in primes_in_n:
        if prime > n:
            break
        if prime >= half:
            factors[prime] = 1
            continue
        factors[prime] = power_in_factorial(n, prime)

    return factors


def get_divisors(factorization: FactorDict) -> list[FactorDict]:
    primes = sorted(factorization.keys())
    ranges = (range(factorization[p] + 1) for p in primes)

    divisors = []
    for powers in itertools.product(*ranges):
        divisors.append({p: a for p, a in zip(primes, powers)})

    return divisors


def get_factorizations_cached(factorization: FactorDict) -> set[tuple[int, ...]]:
    global CACHE

    if not factorization:
        return set()
    tup = tuple(sorted(factorization.items()))
    if tup in CACHE:
        return CACHE[tup]

    divisors = get_divisors(factorization)[1:]
    # print(divisors)
    facts: set[tuple[int, ...]] = {(from_factorization_dict(factorization),)}
    for d in divisors:
        rem = {p: a - d.get(p, 0) for p, a in factorization.items()}
        _facts = get_factorizations_cached(rem)
        for f in _facts:
            new_fact = filter(lambda x: x != 1, [from_factorization_dict(d), *f])
            new_fact = tuple(sorted(new_fact))
            facts.add(new_fact)

    CACHE[tup] = facts

    return facts


def div_power(number: int, prime: int) -> int:
    rem, power = number, 0
    while rem > 0:
        if rem % prime != 0:
            break
        rem //= prime
        power += 1
    return power


@cache
def div_pa(p: int, a: int) -> int:
    """
    The sum of the divisors of p^a, i.e. 1 + p + ... + p^a.
    """
    return (pow(p, a + 1) - 1) // (p - 1)


def num_divisors(factors: FactorDict, mod: int | None = None) -> int:
    """
    The number of divisors of a number, given its factorization.
    """
    return product((power + 1 for power in factors.values()), mod=mod)


def sum_divisors(factors: FactorDict, k: int = 1, mod: int | None = None) -> int:
    """
    The sum of the k-th powers of the divisors of a number (sigma_k), given its factorization.
    With mod, each p^k - 1 has to be invertible modulo mod (e.g. mod is a large prime).
    """
    if k == 0:
        return num_divisors(factors, mod=mod)
    if mod is None:
        if k == 1:
            return product(div_pa(p, a) for p, a in factors.items())
        return product((p ** (k * (a + 1)) - 1) // (p**k - 1) for p, a in factors.items())
    terms = (
        (pow(p, k * (a + 1), mod) - 1) * pow(pow(p, k, mod) - 1, -1, mod)
        for p, a in factors.items()
    )
    return product(terms, mod=mod)


def log_sum_divisors(factors: FactorDict) -> float:
    """
    The natural log of the sum of the divisors, for when the sum itself gets too large.
    """
    return sum(log(div_pa(p, a)) for p, a in factors.items())


class DivisorTable:
    """
    Cached divisor counts and sums for the numbers in a factorization table,
    such as the one from get_factorizations.
    """

    def __init__(self, factorizations: Sequence[FactorDict]):
        self.factorizations = factorizations

    @cache
    def num_divisors(self, number: int) -> int:
        return num_divisors(self.factorizations[number])

    @cache
    def sum_divisors(self, number: int) -> int:
        return sum_divisors(self.factorizations[number])


def get_mobius(limit: int, primes: list[int]) -> SortedList:
    mobius = SortedList([(1, 1)])
    count = len(primes)
    divs = 100
    delta = count // divs
    round = 0

    for i, p in enumerate(primes[::-1]):
        if i and i % delta == 0:
            round += 1
            print(f'{round} % done -- {len(mobius)}')

        new_mob = []
        for n, m in mobius:
            num = n * p
            if num > limit:
                break
            new_mob.append((num, -m))
        for item in new_mob:
            mobius.add(item)
    return mobius


def sieve_direct(n: int) -> list[int]:
    if n < 2:
        return []
    if n == 2:
        return [2]

    candidates = [True for _ in range(0, n + 1)]
    if n > 2:
        candidates[1] = False

    sqrtn = isqrt(n)
    for i in range(2, sqrtn + 1):
        if candidates[i]:
            candidates[i * i : n + 1 : i] = [False] * len(range(i * i, n + 1, i))

    return [k for k in range(2, n + 1) if candidates[k]]


def coprimes(number: int, cutoff: int = 0) -> list[int]:
    numbers = []
    for k in range(1, number):
        if cutoff == 0:
            if gcd(number, k) == 1:
                numbers.append(k)
        else:
            if gcd(number, k) == 1 and k < cutoff:
                numbers.append(k)
    return numbers


def combine_factorizations(fact1, fact2) -> list[tuple[int, int]]:
    # Accepts dicts or lists of (prime, power) pairs
    dict1 = dict(fact1)
    dict2 = dict(fact2)
    for key in dict2:
        try:
            dict1[key] += dict2[key]
        except KeyError:
            dict1[key] = dict2[key]
    return list(dict1.items())


def is_prime_trial(p):
    if p <= 1:
        return False
    elif p > 1:
        factorization = factorize(p)
        if factorization == {p: 1}:
            return True
        else:
            return False
    else:
        return True


def factorial(number: int, mod: int = 0):
    if number < 0:
        print("n needs to be >= 0")
        return -1
    elif number == 0:
        return 1
    else:
        result = 1
        k = 1
        if mod == 0:
            while k <= number:
                result *= k
                k += 1
            return result
        else:
            while k <= number:
                result *= k
                result %= mod
                k += 1
            return result


def euler_phi(factors: FactorDict, mod: int | None = None) -> int:
    """
    Euler's totient of a number, given its factorization.
    """
    return product((pow(p, a - 1, mod) * (p - 1) for p, a in factors.items()), mod=mod)


def log_euler_phi(factors: FactorDict) -> float:
    """
    The natural log of Euler's totient, for when the totient itself gets too large.
    """
    return sum((a - 1) * log(p) + log(p - 1) for p, a in factors.items())


def radical(number) -> int:
    return product(factorize(number))


def gen_pell_solutions(x1: int, y1: int, n: int, N: int, cutoff: int = 0):
    solns = [[x1, y1]]  # fundamental solution to x**2 - n*y**2 == -1
    k = 0
    while k < N:
        xk = solns[k][0]
        yk = solns[k][1]
        x = x1 * xk + n * y1 * yk
        y = x1 * yk + y1 * xk
        if cutoff != 0:
            if x > cutoff or y > cutoff:
                break
        solns.append([x, y])
        k += 1
    return solns


def divides(a: int, b: int) -> bool:
    if a == 0:
        return False
    if b % a == 0:
        return True
    return False


def gcd_extended(a: int, b: int, output: str = "all"):
    s, old_s = 0, 1
    t, old_t = 1, 0
    r, old_r = b, a
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    # Bezout's coeffs, gcd, quotients by the gcd
    if output == "coeffs":
        return old_s, old_t
    elif output == "quotients":
        return t, s
    elif output == "gcd":
        return old_r
    else:
        return old_s, old_t, t, s, old_r


def chinese_rem_coprime(pairs: list):
    # Assumes coprime mods!
    N = product([p for p, _ in pairs])
    return sum(p * (N // q) * mod_inverse(N // q, q) for p, q in pairs) % N


def is_prime(n: int | str, primes: set) -> bool:
    # Needs a dictionary primes
    if n in primes:
        return True
    else:
        return False


def is_prime2(n: int, b: int) -> bool:
    if not pow(b, n - 1, n) == 1:
        return False
    r = n - 1
    while r % 2 == 0:
        r //= 2
    c = pow(b, r, n)
    if c == 1:
        return True
    while 1:
        if c == 1:
            return False
        if c == n - 1:
            return True
        c = pow(c, 2, n)


def primitive_root(prime: int, gen_primes: bool = True, prime_list: list[int] = []) -> int | None:
    phi = prime - 1
    factorization = factorize(phi, None if gen_primes else prime_list)
    # print(factorization)
    factors = list(factorization)
    # print(factors)
    for x in range(1, prime):
        is_primitive = True
        for factor in factors:
            if pow(x, phi // factor, prime) == 1:
                is_primitive = False
                break
        if is_primitive:
            return x


# Fibonacci period modulo m pseudocode
# def fibonacci_period(m):
#     if m==1:
#         return 1
#     if m is prime:
#         let p=m
#         if p==2: return 3
#         if p==5: return 20
#         if p equiv to 1 (mod 10) or p equiv 9 (mod 10):
#             D = the set of even divisors of p-1
#         else:
#             D = the set of divisors of 2p+2 that are not divisors of p+1
#         find the least d in D such that Ud equiv to I(modp) (of course, use modular exponentiation)
#         if Ud equiv to I(modp2):
#             print(p, exit program, publish a paper - you found a Wall-Sun-Sun prime!)
#         return d
#     else:
#         factor m as m = p1**a1...pn**an
#         return lcm(p1**(e1-1)*pi(p1)...)


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================

# Divisor functions


def divisor_sigma(number: int, power: int) -> int:
    fact = list(factorize(number).items())
    if power == 0:
        return num_divisors(dict(fact))
    else:
        prod = 1
        for i in range(len(fact)):
            prime = fact[i][0]
            exponent = fact[i][1]
            prod *= (prime ** ((exponent + 1) * power) - 1) // (prime**power - 1)
        return prod


# Totient


def euler_phi_naive(n: int) -> int:
    return len(coprimes(n))


def euler_phi2(number: int, gen_primes: bool = True, prime_list: list[int] = []) -> float:
    fact = factorize(number, None if gen_primes else prime_list).items()
    prod = number
    for p, _ in fact:
        prod *= (p - 1) / p
    return prod


# Prime counting


def prime_pi2(n: int) -> int:
    if n < 2:
        return 0
    if n == 2:
        return 1
    if n == 3:
        return 2
    index = 4
    count = 0
    factor = 1
    while index <= n:
        factor *= index - 2
        count += factor % index
        index += 1
    return count


def fast_sum_pi(n):
    r = int(n**0.5)
    assert r * r <= n < (r + 1) * (r + 1)
    V = [n // i for i in range(1, r + 1)]
    V += list(range(V[-1] - 1, 0, -1))
    S = {i: i * (i + 1) // 2 - 1 for i in V}
    for p in range(2, r + 1):
        if S[p] > S[p - 1]:  # p is prime
            sp = S[p - 1]
            p2 = p * p
            for v in V:
                if v < p2:
                    break
                S[v] -= p * (S[v // p] - sp)
    return S[n]


def fast_prime_pi(n):
    r = int(n**0.5)
    assert r * r <= n < (r + 1) * (r + 1)
    V = [n // i for i in range(1, r + 1)]
    V += list(range(V[-1] - 1, 0, -1))
    S = {i: i * (i + 1) // 2 - 1 for i in V}
    for p in range(2, r + 1):
        if S[p] > S[p - 1]:  # p is prime
            sp = S[p - 1]
            p2 = p * p
            for v in V:
                if v < p2:
                    break
                S[v] -= p * (S[v // p] - sp)
    return S[n]
