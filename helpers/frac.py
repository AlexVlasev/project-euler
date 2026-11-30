from __future__ import annotations
from math import gcd


class Frac:
    def __init__(self, num: int, den: int):
        g = gcd(num, den)
        self.num = num // g
        self.den = den // g

    def __radd__(self, other: Frac) -> Frac:
        return self + other

    def __add__(self, other: Frac) -> Frac:
        if isinstance(other, int):
            return Frac(self.num + other * self.den, self.den)

        num = self.num * other.den + self.den * other.num
        den = self.den * other.den
        return Frac(num, den)

    def __neg__(self) -> Frac:
        return Frac(-self.num, self.den)

    def __lt__(self, other) -> bool:
        diff = self + (-other)
        # print('--', float(self), other, float(diff))
        return diff.num < 0

    def __eq__(self, other) -> bool:
        return self.den == other.den and self.num == other.num

    def __hash__(self) -> int:
        return hash((self.num, self.den))

    def __repr__(self) -> str:
        return f'{self.num}/{self.den}'

    def __float__(self) -> float:
        return self.num / self.den
