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

FACTS = []
FACTOR_CACHE = dict()
SMALL_P = {2, 3, 5, 7, 11, 13, 17, 19}
CACHE = dict()

FactorDict = dict[int, int]
FactorList = list[tuple[int, int]]


def factorize(number: int, prime_numbers: Iterable[int] | None = None) -> FactorDict:
    """
    Factorize a number via trial division given an optional list of prime numbers
    """
    factors = dict()
    current = number

    if prime_numbers:
        ps = prime_numbers
    else:
        ps = primes(number + 1)

    for p in ps:
        while current % p == 0 and current != 1:
            current = int(current / p)
            if p not in factors:
                factors[p] = 1
            else:
                factors[p] += 1
        if current == 1:
            break
    return factors


def number_of_divisors(number: int) -> int:
    """
    Get the number of unique divisors using a factorization obtained by trial division.
    """
    factors = factorize(number)
    divisors = 1
    for _, power in factors.items():
        divisors *= power + 1
    return divisors


def sum_of_divisors(number: int, div_power: int = 1) -> int:
    """
    Get the sum of unique divisors using a factorization obtained by trial division.
    """
    factors = factorize(number)
    total = 1
    for prime, power in factors.items():
        prime_power = prime**div_power
        total *= int((prime_power ** (power + 1) - 1) / (prime_power - 1))
    return total


def _mod(number: int, mod: int | None = None):
    if mod:
        return number % mod
    else:
        return number


def sod_log_function(p: int, power: int, modNumber: int | None = None) -> float:
    return power * log(p) - log(p - 1)


def sod_function(p: int, power: int, modNumber: int | None = None) -> int:
    prime_power = pow(p, power)
    denominator = p - 1
    return (prime_power - 1) // denominator


def sod_function_mod(p: int, power: int, modNumber: int | None = None) -> int:
    prime_power = pow(p, power + 1, modNumber)
    denominator = pow(p - 1, -1, modNumber)
    return (prime_power - 1) // denominator


# Sum of divisors functions
SOD_FUNCTIONS = {
    'log': sod_log_function,
    'normal': sod_function,
    'modded': sod_function_mod,
}


def get_factorizations(limit: int, prime_numbers: Sequence[int] | None = None) -> list[FactorDict]:
    """
    Factorize a list of integers given an optional list of prime numbers.
    """
    if prime_numbers:
        ps = prime_numbers
    else:
        ps = primes(limit)

    factorizations = [dict() for _ in range(limit)]
    for p in ps:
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
        if limit and prime > limit:
            return
        yield prime


def get_factorizations_with_sieve(limit: int, primes: Iterable | None = None) -> list[FactorDict]:
    _primes = primes if primes else sieve(limit)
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
        return product((power + 1 for power in self._factors.values()), mod=mod)

    def __choose_sod_function(self, mod: int | None = None, logged: bool = False) -> Callable:
        if logged:
            return SOD_FUNCTIONS['log']

        if mod:
            return SOD_FUNCTIONS['modded']

        def modded(args, mod):
            func = SOD_FUNCTIONS['normal']
            result = func(*args, modNumber=mod)
            return result

        return modded

    def sum_divisors(self, mod: int | None = None, logged: bool = False) -> int:
        element = self.__choose_sod_function(mod=mod, logged=logged)
        generator = (element(p, power, modNumber=mod) for p, power in self.factors.items())
        if logged:
            return sum(generator)

        result = product(generator, mod)
        return _mod(result, mod)

    def to_product(self) -> int:
        return product(p**power for p, power in self.factors.items())

    def square_free(self) -> bool:
        for power in self.factors.values():
            if power > 1:
                return False
        return True

    def phi(self) -> int:
        return product([p ** (a - 1) * (p - 1) for p, a in self.factors.items()])

    def __str__(self):
        return str(self.factors)


class FactorizationWithList:
    """
    Perform multiplicative operations on numbers given their factorizations.
    This is an alternative class that uses a fixed list of prime_numbers.
    """

    def __init__(self, powers: list, prime_numbers: list[int], mod: int | None = None):
        self.powers = powers
        self.prime_numbers = prime_numbers
        self.length = len(prime_numbers)
        self.mod = mod

    def __pow__(self, exponent: int) -> FactorizationWithList:
        for index in range(self.length):
            self.powers[index] *= exponent
        return self

    def __mul__(self, other: FactorizationWithList) -> FactorizationWithList:
        powers = other.powers
        for index in range(self.length):
            self.powers[index] += powers[index]
        return self

    def __truediv__(self, other: FactorizationWithList) -> FactorizationWithList:
        powers = other.powers
        for index in range(self.length):
            self.powers[index] -= powers[index]
        return self

    def num_divisors(self, mod: int | None = None) -> int:
        return product((power + 1 for power in self.powers), mod=mod)

    def __choose_sod_function(self, mod: int | None = None) -> Callable:
        if mod:
            return SOD_FUNCTIONS['modded']

        def modded(args, modNumber):
            func = SOD_FUNCTIONS['normal']
            result = func(*args, modNumber=modNumber)
            return result

        return modded

    def sum_divisors(self, mod: int | None = None) -> int:
        element = self.__choose_sod_function(mod)
        generator = (element(prime, power, modNumber=mod) for prime, power in zip(self.prime_numbers, self.powers))
        result = product(generator, mod)
        return _mod(result, mod)

    def to_product(self) -> int:
        generator = (
            pow(prime, power, self.mod) for prime, power in zip(self.prime_numbers, self.powers)
        )
        return product(generator, mod=self.mod)

    def square_free(self) -> bool:
        for power in self.powers:
            if power > 1:
                return False
        return True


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
        divided /= prime
        power += int(divided)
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
    while rem > 1:
        rem /= prime
        power += int(rem)
    return power


@cache
def div_pa(p: int, a: int) -> int:
    return (pow(p, a + 1) - 1) // (p - 1)


@cache
def sum_divs(number: int) -> int:
    factors = FACTS[number]
    prod = 1
    for prime, power in factors.items():
        prod *= div_pa(prime, power)
    return prod


@cache
def num_divs(r: int) -> int:
    factors = FACTS[r]
    prod = 1
    for power in factors.values():
        prod *= power + 1
    return prod


def factor_integer_cached(number: int, primes: Iterable[int]) -> FactorDict:
    global FACTOR_CACHE

    if number in (2, 3, 5):
        return {number: 1}

    if number in FACTOR_CACHE:
        return FACTOR_CACHE[number]

    limit = number + 1
    factorization = dict()

    current = number
    for p in primes:
        if p > limit:
            break
        if current == 1:
            break
        while current % p == 0:
            current //= p
            if p not in factorization:
                factorization[p] = 0
            factorization[p] += 1

    FACTOR_CACHE[number] = factorization

    return factorization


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


def factor_trial(number: int, primes: list[int]) -> FactorDict:
    if number == 1:
        return dict()

    num = number
    factors = dict()
    root = isqrt(number)
    print(number)
    for prime in primes:
        if num == prime:
            factors[prime] = factors.get(prime, 0) + 1
            num //= prime
        if prime > root:
            break
        while num % prime == 0:
            factors[prime] = factors.get(prime, 0) + 1
            num //= prime

    if num == 1:
        return factors

    factors_2 = factor_trial(num, primes)
    for prime, a in factors_2.items():
        factors[prime] = factors.get(prime, 0) + a

    return factors


def sieve_direct(n: int, func: Callable | None = None):
    candidates = [True for _ in range(0, n + 1)]
    i = 2
    while i <= sqrt(n):
        if candidates[i]:
            j = i**2
            while j <= n:
                candidates[j] = False
                j += i
        i += 1
    _primes = [k for k in range(0, n + 1) if candidates[k]]
    if func is None:
        return _primes[2:]
    else:
        return func(_primes[2:])


def sieve_direct2(n: int) -> list[int]:
    np1 = n + 1
    s = list(range(np1))
    s[1] = 0
    sqrtn = int(round(n**0.5))
    for i in range(2, sqrtn + 1):
        if s[i]:
            s[i * i : np1 : i] = [0] * len(range(i * i, np1, i))
    return list(filter(None, s))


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


def euler_phi_naive(n: int) -> int:
    return len(coprimes(n))


def factor_trial2(n: int, gen_primes: bool = True, prime_list: list[int] = []) -> FactorList:
    if n < 2:
        return []
    elif n % 2 == 0:
        return simple_fact(n, 2, gen_primes, prime_list)
    elif n % 3 == 0:
        return simple_fact(n, 3, gen_primes, prime_list)
    elif n % 5 == 0:
        return simple_fact(n, 5, gen_primes, prime_list)
    elif n % 7 == 0:
        return simple_fact(n, 7, gen_primes, prime_list)
    else:
        factorization = []
        root = int(np.sqrt(n))
        if gen_primes:
            primes = sieve_direct(root + 1)
        else:
            primes = prime_list
        index = 0
        p = 1
        while n > 1 and p <= root and index < len(primes):
            p = primes[index]
            if n % p == 0:
                power = div_power(n, p)
                factorization.append((p, power))
                n //= p**power
            index += 1
        if n > 1 and len(factorization) == 0:
            factorization = [(n, 1)]
        elif n > 1 and len(factorization) > 0:
            factorization.append((n, 1))
        return factorization


def combine_factorizations(fact1: list, fact2: list) -> list[tuple[int, int]]:
    dict1 = dict(fact1)
    dict2 = dict(fact2)
    for key in dict2:
        try:
            dict1[key] += dict2[key]
        except KeyError:
            dict1[key] = dict2[key]
    return list(dict1.items())


def simple_fact(n: int, p: int, gen_primes: bool = True, prime_list: list[int] = []):
    power = div_power(n, p)
    num = pow(p, power)
    fact = factor_trial2(n // num, gen_primes, prime_list)
    return combine_factorizations([(p, power)], fact)


def is_prime_trial(p):
    if p == 1:
        return False
    elif p > 1:
        factorization = factor_trial2(p)
        if len(factorization) == 1 and factorization[0][1] == 1:
            return True
        else:
            return False
    else:
        return True


def from_factorization_list(factorization) -> int:
    return product(map(lambda x: x[0] ** x[1], factorization))


def num_of_divisors_list(factorization: FactorList) -> int:
    return product([pair[1] + 1 for pair in factorization])


def divisor_sigma(number: int, power: int) -> int:
    fact = factor_trial2(number)
    if power == 0:
        return num_of_divisors_list(fact)
    else:
        prod = 1
        for i in range(len(fact)):
            prime = fact[i][0]
            exponent = fact[i][1]
            prod *= (prime ** ((exponent + 1) * power) - 1) / (prime**power - 1)
        return prod


def sum_of_divisors_list(factorization: FactorList) -> int:
    generator = ((p ** (a + 1) - 1) // (p - 1) for p, a in factorization)
    return int(product(generator))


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


def euler_phi(number: int, gen_primes: bool = True, prime_list: list[int] = []) -> int:
    fact = factor_trial2(number, gen_primes, prime_list)
    return product([p ** (a - 1) * (p - 1) for p, a in fact])


def euler_phi_log(number: int, gen_primes: bool = True, prime_list: list[int] = []) -> float:
    fact = factor_trial2(number, gen_primes, prime_list)
    return sum([(a - 1) * log(p) + log(p - 1) for p, a in fact])


def euler_phi2(number: int, gen_primes: bool = True, prime_list: list[int] = []) -> float:
    fact = factor_trial2(number, gen_primes, prime_list)
    prod = number
    for p, _ in fact:
        prod *= (p - 1) / p
    return prod


def radical(number) -> int:
    fact = factor_trial2(number)
    primes = (p for p, _ in fact)
    return product(primes)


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


def prime_pi(number) -> int:
    index = 4
    count = 0
    while index <= number:
        count += factorial(index - 2, mod=index)
        index += 1
    return count


def prime_pi2(n: int) -> int:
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
    factorization = factor_trial2(phi, gen_primes=gen_primes, prime_list=prime_list)
    # print(factorization)
    factors = [x[0] for x in factorization]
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
