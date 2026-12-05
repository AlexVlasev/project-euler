from functools import cache
from itertools import count, compress
from math import isqrt, sqrt
from collections.abc import Generator, Sequence, Iterator

from eulerlib.iteration import product

SMALL_P = {2, 3, 5, 7, 11, 13, 17, 19}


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

        # original test entry: ideone.com/WFv4f
        # s is an endless count, so the loop above always sets m
        sieve[m] = s  # pyright: ignore[reportPossiblyUnboundVariable]


def sieve(limit: int | None = None) -> Generator[int]:
    for prime in postponed_sieve():
        if limit is not None and prime > limit:
            return
        yield prime


def sieve_direct(
    limit: int,
    iterator: bool = False,
    return_raw: bool = False,
) -> list[int] | compress | bytearray:
    if limit < 2:
        return bytearray(max(0, limit + 1)) if return_raw else []

    candidates = bytearray(b"\x01") * (limit + 1)
    candidates[0] = 0
    candidates[1] = 0

    sqrtn = isqrt(limit)
    for div in range(2, sqrtn + 1):
        if candidates[div]:
            length = limit // div - div + 1
            candidates[div * div : limit + 1 : div] = b"\x00" * length

    if return_raw:
        return candidates
    if iterator and return_raw:
        raise print('Warning: raw primes list is returned directly, not as an iterator')

    it = compress(range(0, limit + 1), candidates)
    if iterator:
        return it

    return list(it)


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


def is_prime(n: int | str, primes: set) -> bool:
    # Needs a dictionary primes
    if n in primes:
        return True
    else:
        return False


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================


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


def primorial(limit: int) -> int:
    """
    Get the primorial product (i.e. 2 * 3 * 5 * 7 * 11 ...) up to a limit.
    """
    return product(sieve(limit))


def primorial_prime(k: int, prime_numbers: Sequence[int]) -> int:
    """
    Get the primorial product of the first k primes.
    """
    return product(prime_numbers[:k])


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
