from functools import reduce

from helpers.number_theory import factor_trial2


def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a


def lcm(a, b):
    return (a * b) / gcd(a, b)


def isPrime(p):
    return (p > 1) and all(f == p for f, e in factored(p))


primeList = [2, 3, 5, 7]


def primes():
    for p in primeList:
        yield p
    while 1:
        p += 2
        while not isPrime(p):
            p += 2
        primeList.append(p)
        yield p


def factored(a):
    for p in primes():
        j = 0
        while a % p == 0:
            a /= p
            j += 1
        if j > 0:
            yield (p, j)
        if a < p * p:
            break
    if a > 1:
        yield (a, 1)


def multOrdr1(a, pair):
    p, e = pair
    m = p**e
    t = (p - 1) * (p ** (e - 1))  #  = Phi(p**e) where p prime
    qs = [
        1,
    ]
    for f in factored(t):
        qs = [q * f[0] ** j for j in range(1 + f[1]) for q in qs]
    qs.sort()

    for q in qs:
        if pow(a, q, m) == 1:
            break
    return q


def multOrder(num, mod):
    assert gcd(num, mod) == 1
    mofs = (multOrdr1(num, r) for r in factored(mod))
    return reduce(lcm, mofs, 1)


if __name__ == "__main__":
    print(multOrder(37, 1000))  # 100
    b = 10**20 - 1
    print(multOrder(2, b))  # 3748806900
    print(multOrder(17, b))  # 1499522760
    b = 100001
    print(multOrder(54, b))
    print(pow(54, multOrder(54, b), b))
    if any((1 == pow(54, r, b)) for r in range(1, multOrder(54, b))):
        print('Exists a power r < 9090 where pow(54,r,b)==1')
    else:
        print('Everything checks.')


def mod_inverse(a, n):
    """Outputs the inverse of "a" mod n, i.e. a solution t to x*t == 1 mod n"""
    t, new_t = 0, 1
    r, new_r = n, a
    while new_r != 0:
        q = r / new_r
        t, new_t = new_t, t - q * new_t
        r, new_r = new_r, r - q * new_r
    # print(new_r, new_t, q)
    if r > 1:
        # Here "a" is not invertible.
        return None
    elif t < 0:
        # Since it outputs |t| < n, we need to add n to make it > 0
        t = t + n
    return t


def primitive_root(prime, gen_primes=True, prime_list=[]):
    phi = prime - 1
    factorization = factor_trial2(phi, gen_primes=gen_primes, prime_list=prime_list)
    # print(factorization)
    factors = [x[0] for x in factorization]
    # print(factors)
    for x in range(1, prime):
        is_primitive = True
        for factor in factors:
            if pow(x, phi / factor, prime) == 1:
                is_primitive = False
                break
        if is_primitive:
            return x
