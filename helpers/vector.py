from __future__ import annotations
from math import sqrt


class Vector:
    def __init__(self, *values: float) -> None:
        self.values = values

    def validate_vector(self, other: Vector) -> None:
        if len(self) != len(other):
            raise ValueError(f'Vectors have different sizes: {len(self)} and {len(other)}')

    def dot(self, other: Vector) -> float:
        self.validate_vector(other)
        return sum(u * v for u, v in zip(self, other))

    def cross(self, other: Vector) -> Vector:
        if len(self) != 3 or len(other) != 3:
            raise ValueError('The cross product is only defined for 3D vectors')
        ax, ay, az = self
        bx, by, bz = other
        return Vector(ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)

    def scaled(self, factor: float) -> Vector:
        return Vector(*(v * factor for v in self))

    def mag(self) -> float:
        return sqrt(self.dot(self))

    def mag_manhattan(self) -> float:
        return sum(abs(v) for v in self)

    def get_unit_vector(self) -> Vector:
        mag = self.mag()
        if mag == 0:
            raise ValueError('Cannot get the unit vector of a zero vector')
        return self / mag

    def __len__(self) -> int:
        return len(self.values)

    def __getitem__(self, index: int) -> float:
        return self.values[index]

    def __iter__(self):
        return iter(self.values)

    def __add__(self, other: object) -> Vector:
        if isinstance(other, int) and other == 0:
            return self
        if not isinstance(other, Vector):
            return NotImplemented
        self.validate_vector(other)
        return Vector(*(u + v for u, v in zip(self, other)))

    def __radd__(self, other: object) -> Vector:
        return self.__add__(other)

    def __sub__(self, other: object) -> Vector:
        if isinstance(other, int) and other == 0:
            return self
        if not isinstance(other, Vector):
            return NotImplemented
        self.validate_vector(other)
        return Vector(*(u - v for u, v in zip(self, other)))

    def __rsub__(self, other: object) -> Vector:
        if isinstance(other, int) and other == 0:
            return -self
        return NotImplemented

    def __neg__(self) -> Vector:
        return Vector(*(-v for v in self))

    def __mul__(self, other: object) -> Vector:
        if isinstance(other, (int, float)):
            return self.scaled(other)
        return NotImplemented

    def __rmul__(self, other: object) -> Vector:
        return self.__mul__(other)

    def __truediv__(self, other: object) -> Vector:
        if isinstance(other, (int, float)):
            return Vector(*(v / other for v in self))
        return NotImplemented

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vector):
            return False
        if len(self) != len(other):
            return False
        return all(u == v for u, v in zip(self, other))

    def __hash__(self) -> int:
        return hash(self.values)

    def __abs__(self) -> float:
        return self.mag()

    def __repr__(self) -> str:
        values = ', '.join(repr(v) for v in self)
        return f'Vector({values})'

    def __str__(self) -> str:
        values = ', '.join(f'{v:.2f}' for v in self)
        return f'({values})'
