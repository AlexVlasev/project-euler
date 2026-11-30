from math import gcd, lcm
from collections.abc import Generator
from functools import reduce


def is_prime(p: int) -> bool:
    return (p > 1) and all(f == p for f, e in factored(p))


primes_list = [2, 3, 5, 7]


def primes() -> Generator[int]:
    for prime in primes_list:
        yield prime
    while 1:
        prime += 2
        while not is_prime(prime):
            prime += 2
        primes_list.append(prime)
        yield prime


def factored(number: int) -> Generator[tuple[int, int]]:
    for prime in primes():
        index = 0
        while number % prime == 0:
            number //= prime
            index += 1
        if index > 0:
            yield (prime, index)
        if number < prime * prime:
            break
    if number > 1:
        yield (number, 1)


def mult_order_1(number: int, pair: tuple[int, int]) -> int:
    prime, exponent = pair
    mod = prime**exponent
    phi = (prime - 1) * (prime ** (exponent - 1))  #  = Phi(p**e) where p prime
    powers = [1]
    for factor in factored(phi):
        powers = [power * factor[0] ** index for index in range(1 + factor[1]) for power in powers]
    powers.sort()

    found = False
    for power in powers:
        if pow(number, power, mod) == 1:
            found = True
            break
    return power if found else -1


def mult_order(num: int, mod: int) -> int:
    assert gcd(num, mod) == 1
    mofs = (mult_order_1(num, r) for r in factored(mod))
    return reduce(lcm, mofs, 1)


def mod_inverse(number: int, mod: int) -> int | None:
    """Outputs the modular inverse of a number"""
    t, new_t = 0, 1
    r, new_r = mod, number
    while new_r != 0:
        q = r // new_r
        t, new_t = new_t, t - q * new_t
        r, new_r = new_r, r - q * new_r
    # print(new_r, new_t, q)
    if r > 1:
        # Here "a" is not invertible.
        return None
    elif t < 0:
        # Since it outputs |t| < n, we need to add n to make it > 0
        t = t + mod
    return t


if __name__ == "__main__":
    print(mult_order(37, 1000))  # 100
    b = 10**20 - 1
    print(mult_order(2, b))  # 3748806900
    print(mult_order(17, b))  # 1499522760
    b = 100001
    print(mult_order(54, b))
    print(pow(54, mult_order(54, b), b))
    if any((1 == pow(54, r, b)) for r in range(1, mult_order(54, b))):
        print('Exists a power r < 9090 where pow(54,r,b)==1')
    else:
        print('Everything checks.')
