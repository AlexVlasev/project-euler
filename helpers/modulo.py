from helpers.decorators import timed
from helpers.multiplicative_order import multOrder


class NotInvertibleError(Exception):
    def __init__(self, number, mod):
        self.number = number
        self.mod = mod

    def __str__(self):
        return 'The number {} is not invertible modulo {}'.format(self.number, self.mod)


def assert_same_mod(n, m):
    assert (
        n.mod == m.mod
    ), "The numbers {} and {} cannot be operated on since they are not in the same ring".format(
        str(n), str(m)
    )


def gcd(a, b):
    if b == 0:
        return a
    else:
        return gcd(b, a % b)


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


class Modulo:
    def __init__(self, number, modulo):
        self.mod = modulo
        self.num = number % self.mod

    def __repr__(self):
        return str(self)

    def __str__(self):
        return "[{}]_{}".format(self.num, self.mod)

    def __neg__(self):
        return Modulo(self.mod - self.num, self.mod)

    def __add__(self, other):
        if type(other) == int:
            return Modulo((self.num + other) % self.mod, self.mod)
        else:
            assert_same_mod(self, other)
            return Modulo((self.num + other.num) % self.mod, self.mod)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if type(other) == int:
            return Modulo((self.num * other) % self.mod, self.mod)
        else:
            assert_same_mod(self, other)
            return Modulo((self.num * other.num) % self.mod, self.mod)

    def invert(self):
        if gcd(self.num, self.mod) == 1:
            return Modulo(mod_inverse(self.num, self.mod), self.mod)
        else:
            raise NotInvertibleError(self.num, self.mod)

    def __div__(self, other):
        if type(other) == int:
            return self * Modulo(other, self.mod).invert()
        else:
            return self * other.invert()

    def __pow__(self, power):
        if power < 0:
            return Modulo(pow(self.invert().num, -power, self.mod), self.mod)
        else:
            return Modulo(pow(self.num, power, self.mod), self.mod)

    @staticmethod
    def order(self):
        return multOrder(self.num, self.mod)


if __name__ == '__main__':

    @timed
    def foo(n):
        a = Modulo(0, n)
        for k in range(100 * n):
            a += 1

    @timed
    def bar(n):
        a = Modulo(0, n)
        for k in range(100 * n):
            a += Modulo(1, n)

    foo(1000)
    bar(1000)
