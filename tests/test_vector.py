from math import isclose, sqrt

import pytest
from hypothesis import given, strategies as st

from eulerlib.geometry.vector import Vector

ints = st.integers(min_value=-(10**6), max_value=10**6)
triples = st.tuples(ints, ints, ints)


@given(triples, triples, ints)
def test_vector_arithmetic(a, b, k):
    u, v = Vector(*a), Vector(*b)
    assert u + v == Vector(*(x + y for x, y in zip(a, b)))
    assert u - v == Vector(*(x - y for x, y in zip(a, b)))
    assert u * k == k * u == u.scaled(k) == Vector(*(x * k for x in a))
    assert -u == Vector(*(-x for x in a))


def test_vector_sequence_protocol():
    u = Vector(1, -2, 3)
    assert len(u) == 3
    assert (u[0], u[1], u[-1]) == (1, -2, 3)
    assert list(u) == [1, -2, 3]
    assert repr(u) == 'Vector(1, -2, 3)'
    assert str(u) == '(1.00, -2.00, 3.00)'


def test_vector_division_and_float_scaling():
    assert Vector(2, 4) * 0.5 == Vector(1.0, 2.0)
    assert Vector(2, 4) / 4 == Vector(0.5, 1.0)


def test_vector_zero_identity():
    u = Vector(1, 2)
    assert u + 0 == 0 + u == u - 0 == u
    assert 0 - u == -u
    assert sum([Vector(1, 2), Vector(3, 4), Vector(5, 6)]) == Vector(9, 12)


def test_vector_equality():
    assert Vector(1, 2) == Vector(1, 2)
    assert Vector(1, 2) == Vector(1.0, 2.0)
    assert Vector(1, 2) != Vector(2, 1)
    assert Vector(1, 2) != Vector(1, 2, 0)
    assert Vector(1, 2) != (1, 2)


def test_vector_size_mismatch():
    with pytest.raises(ValueError):
        _ = Vector(1, 2) + Vector(1, 2, 3)
    with pytest.raises(ValueError):
        _ = Vector(1, 2) - Vector(1, 2, 3)
    with pytest.raises(ValueError):
        Vector(1, 2).dot(Vector(1, 2, 3))


@pytest.mark.parametrize(
    'op',
    [
        lambda u: u + 1,
        lambda u: u + (1, 2),
        lambda u: u - 1,
        lambda u: 1 - u,
        lambda u: u * u,
        lambda u: u * '2',
        lambda u: u / u,
    ],
)
def test_vector_invalid_operands(op):
    with pytest.raises(TypeError):
        op(Vector(1, 2))


@given(triples, triples)
def test_dot_and_mag(a, b):
    u, v = Vector(*a), Vector(*b)
    assert u.dot(v) == v.dot(u) == sum(x * y for x, y in zip(a, b))
    assert isclose(u.mag(), sqrt(sum(x * x for x in a)))
    assert abs(u) == u.mag()
    assert u.mag_manhattan() == sum(abs(x) for x in a)


@given(triples, triples)
def test_cross(a, b):
    u, v = Vector(*a), Vector(*b)
    w = u.cross(v)
    assert w.dot(u) == 0 and w.dot(v) == 0
    assert v.cross(u) == -w


def test_cross_examples():
    assert Vector(1, 0, 0).cross(Vector(0, 1, 0)) == Vector(0, 0, 1)
    with pytest.raises(ValueError):
        Vector(1, 2).cross(Vector(3, 4))


def test_unit_vector():
    assert Vector(3, 4).get_unit_vector() == Vector(0.6, 0.8)
    assert isclose(Vector(1, 2, 3).get_unit_vector().mag(), 1)
    with pytest.raises(ValueError):
        Vector(0, 0).get_unit_vector()


def test_vector_hashable():
    assert len({Vector(1, 2), Vector(1, 2), Vector(1.0, 2.0)}) == 1
    assert {Vector(1, 2): 'a'}[Vector(1, 2)] == 'a'
    assert hash(Vector()) == hash(())
    assert Vector() == Vector()
