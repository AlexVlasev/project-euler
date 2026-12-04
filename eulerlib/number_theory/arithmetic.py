from __future__ import annotations

from functools import cache
from math import log
from collections.abc import Sequence

from sortedcontainers.sortedlist import SortedList

from eulerlib.number_theory.factorization import FactorDict, factorize
from eulerlib.iteration import product
from math import gcd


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

    def __hash__(self) -> int:
        return hash(','.join(map(str, self.factors.items())))


def build_factorizations(
    limit, primes: list[int], verbose: bool = False
) -> dict[int, Factorization]:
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
        if verbose:
            print(f'Factorization Step: {count:03d} -- Num newbers: {len(new_facts):,}')
        if not new_facts:
            break
    return factorizations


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


def get_mobius(limit: int, primes: list[int], verbose: bool = False) -> SortedList:
    mobius = SortedList([(1, 1)])
    count = len(primes)
    divs = 100
    delta = count // divs
    round = 0

    for i, p in enumerate(primes[::-1]):
        if verbose and delta != 0 and i and i % delta == 0:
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


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================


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


def euler_phi_naive(n: int) -> int:
    # phi(n) counts 1 <= k <= n coprime to n; coprimes(n) stops below n, which only matters for 1
    if n <= 0:
        return 0
    if n == 1:
        return 1
    return len(coprimes(n))


def euler_phi2(number: int, gen_primes: bool = True, prime_list: list[int] = []) -> float:
    fact = factorize(number, None if gen_primes else prime_list).items()
    prod = number
    for p, _ in fact:
        prod *= (p - 1) / p
    return prod
