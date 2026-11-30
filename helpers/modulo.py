from __future__ import annotations

from math import gcd
from helpers.decorators import timed
from helpers.multiplicative_order import mult_order, mod_inverse


class NotInvertibleError(Exception):
    def __init__(self, number, mod):
        self.number = number
        self.mod = mod

    def __str__(self):
        return f'The number {self.number} is not invertible modulo {self.mod}'


class Modulo:
    def __init__(self, number: int, modulo: int):
        self.mod = modulo
        self.num = number % self.mod

    def __repr__(self) -> str:
        return str(self)

    def __str__(self) -> str:
        return f'[{self.num}]_{self.mod}'

    def __neg__(self) -> Modulo:
        return Modulo(self.mod - self.num, self.mod)

    def __add__(self, other: Modulo | int) -> Modulo:
        if isinstance(other, int):
            return Modulo((self.num + other) % self.mod, self.mod)
        else:
            self.assert_same_mod(self, other)
            return Modulo((self.num + other.num) % self.mod, self.mod)

    def __sub__(self, other: Modulo) -> Modulo:
        return self + (-other)

    def __mul__(self, other: Modulo) -> Modulo:
        if type(other) == int:
            return Modulo((self.num * other) % self.mod, self.mod)
        else:
            self.assert_same_mod(self, other)
            return Modulo((self.num * other.num) % self.mod, self.mod)

    def invert(self) -> Modulo:
        if gcd(self.num, self.mod) == 1:
            return Modulo(mod_inverse(self.num, self.mod), self.mod)
        else:
            raise NotInvertibleError(self.num, self.mod)

    def __div__(self, other: Modulo) -> Modulo:
        if type(other) == int:
            return self * Modulo(other, self.mod).invert()
        else:
            return self * other.invert()

    def __pow__(self, power: int) -> Modulo:
        if power < 0:
            return Modulo(pow(self.invert().num, -power, self.mod), self.mod)
        else:
            return Modulo(pow(self.num, power, self.mod), self.mod)

    @staticmethod
    def assert_same_mod(n: Modulo, m: Modulo) -> None:
        if n.mod != m.mod:
            raise AssertionError(
                f'The numbers {n} and {m} cannot be operated on since they are not in the same ring'
            )

    def order(self) -> int:
        return mult_order(self.num, self.mod)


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
