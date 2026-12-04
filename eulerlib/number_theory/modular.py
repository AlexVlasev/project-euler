from math import gcd, lcm
from functools import reduce
from typing import Iterable

from eulerlib.errors import InvalidArgumentError
from eulerlib.number_theory.factorization import factorize
from eulerlib.iteration import product


def divides(a: int, b: int) -> bool:
    if a == 0:
        return False
    if b % a == 0:
        return True
    return False


def primitive_root(prime: int, gen_primes: bool = True, prime_list: list[int] = []) -> int | None:
    phi = prime - 1
    factorization = factorize(phi, prime_numbers=None if gen_primes else prime_list)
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


def mod_inverse(number: int, mod: int) -> int | None:
    """Outputs the modular inverse of a number, or None if it is not invertible"""
    try:
        return pow(number, -1, mod)
    except ValueError:
        return None


def mult_order_1(number: int, pair: tuple[int, int], primes: Iterable[int] | None = None) -> int:
    """Multiplicative order of number modulo prime**exponent, or -1 if they are not coprime"""
    prime, exponent = pair
    mod = prime**exponent
    phi = (prime - 1) * (prime ** (exponent - 1))  #  = Phi(p**e) where p prime
    powers = [1]
    for factor, power_of_factor in factorize(phi, prime_numbers=primes).items():
        powers = [power * factor**index for index in range(1 + power_of_factor) for power in powers]
    powers.sort()

    for power in powers:
        if pow(number, power, mod) == 1:
            return power
    return -1


def mult_order(num: int, mod: int, primes: Iterable[int] | None = None) -> int:
    if gcd(num, mod) != 1:
        raise InvalidArgumentError(f'{num} and {mod} must be coprime')
    mofs = (mult_order_1(num, r) for r in factorize(mod, prime_numbers=primes).items())
    return reduce(lcm, mofs, 1)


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
    N = product([q for _, q in pairs])
    return sum(p * (N // q) * mod_inverse(N // q, q) for p, q in pairs) % N
