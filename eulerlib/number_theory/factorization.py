import itertools
from math import isqrt
from collections.abc import Iterable, Sequence

from eulerlib.iteration import product
from eulerlib.number_theory.primes import sieve

FactorDict = dict[int, int]

FACTOR_CACHE = dict()
CACHE = dict()


def factorize(
    number: int,
    prime_numbers: Iterable[int] | None = None,
    cached: bool = False,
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
        primes_in_n = sieve(n)

    half = n // 2 + 1
    for prime in primes_in_n:
        if prime > n:
            break
        if prime >= half:
            factors[prime] = 1
            continue
        factors[prime] = power_in_factorial(n, prime)

    return factors


def radical(number) -> int:
    return product(factorize(number))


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
