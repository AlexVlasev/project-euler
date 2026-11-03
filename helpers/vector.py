from math import acos


class Vector:
    def __init__(self, *values):
        self.values = values

    def __getitem__(self, index):
        return self.values[index]

    def __add__(self, other):
        return Vector(*(a + b for a, b in zip(self.values, other.values)))

    def __radd__(self, other):
        return self + other

    def __sub__(self, other):
        return self + (other * (-1))

    def __mul__(self, other):
        return Vector(*((a * other) for a in self.values))

    def __rmul__(self, other):
        return self * other

    def __neg__(self):
        return self * (-1)

    def mag(self):
        return sum(abs(v) for v in self.values)

    def __repr__(self):
        values = ', '.join((f'{v}' for v in self.values))
        return f'Vec({values})'


def dot(u, v):
    return sum(uu * vv for uu, vv in zip(u, v))


def angle(u, v, rs):
    return acos(dot(u, v) / rs)

