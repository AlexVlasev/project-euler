from math import isqrt

import pytest
from hypothesis import given, strategies as st

from eulerlib.numbers.checkers import icbrt, is_cube, is_palindrome, is_pandigital, is_square
from eulerlib.errors import InvalidArgumentError


def reference_cube_root(n: int) -> int:
    # Largest r with r**3 <= n, for n >= 0
    lo, hi = 0, 1
    while hi**3 <= n:
        hi *= 2
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if mid**3 <= n:
            lo = mid
        else:
            hi = mid
    return lo


@pytest.mark.parametrize('obj', [0, 7, 121, 9009, 906609, '', 'a', 'abba', 'racecar', '101', 1.1])
def test_is_palindrome_true(obj):
    assert is_palindrome(obj)


@pytest.mark.parametrize('obj', [10, 123, 9008, 'ab', 'abca', -121, 1.2])
def test_is_palindrome_false(obj):
    assert not is_palindrome(obj)


def test_is_palindrome_binary_string():
    assert is_palindrome(bin(585)[2:])
    assert not is_palindrome(bin(584)[2:])


@pytest.mark.parametrize('obj', [[1, 2, 1], (1,), None])
def test_is_palindrome_invalid_type(obj):
    with pytest.raises(InvalidArgumentError):
        is_palindrome(obj)


def test_is_pandigital():
    assert is_pandigital(1234567890)
    assert is_pandigital('9876543210')
    assert is_pandigital(123456789, min_digit=1)
    assert not is_pandigital(123456789)
    assert is_pandigital(4231, min_digit=1, max_digit=4)
    assert not is_pandigital(4221, min_digit=1, max_digit=4)
    # Extra and repeated digits are allowed
    assert is_pandigital(11234567899, min_digit=1)
    assert is_pandigital('-1234567', min_digit=1, max_digit=6)
    assert is_pandigital(123.4567809)


def test_is_pandigital_invalid_arguments():
    with pytest.raises(InvalidArgumentError):
        is_pandigital(123, min_digit=3, max_digit=2)
    with pytest.raises(InvalidArgumentError):
        is_pandigital([1, 2, 3])


def test_is_pandigital_exact():
    assert is_pandigital(391867254, min_digit=1, exact=True)
    assert is_pandigital('2143', min_digit=1, max_digit=4, exact=True)
    assert is_pandigital(9876543210, exact=True)
    assert not is_pandigital(11234567899, min_digit=1, exact=True)
    assert not is_pandigital(1234567890, min_digit=1, exact=True)
    assert not is_pandigital(1223, min_digit=1, max_digit=3, exact=True)
    assert not is_pandigital(1234.5, min_digit=1, max_digit=5, exact=True)


@given(st.integers(min_value=0, max_value=10**10))
def test_is_pandigital_exact_matches_reference(n):
    for min_digit in (0, 1):
        for max_digit in range(min_digit, 10):
            expected = sorted(str(n)) == [str(k) for k in range(min_digit, max_digit + 1)]
            assert is_pandigital(n, min_digit, max_digit, exact=True) == expected


def test_is_square_small():
    for n in range(10**5):
        assert is_square(n) == (isqrt(n) ** 2 == n), n


@given(st.integers(min_value=0, max_value=10**15))
def test_is_square_near_squares(root):
    n = root * root
    assert is_square(n)
    assert root == 0 or not is_square(n + 1)
    assert root <= 1 or not is_square(n - 1)


@given(st.integers(min_value=2, max_value=10**200))
def test_is_square_large(root):
    n = root * root
    assert is_square(n)
    assert not is_square(n + 1)
    assert not is_square(n - 1)


def test_is_square_large_examples():
    assert is_square((2**60 + 3) ** 2)
    assert is_square(10**400)


@pytest.mark.parametrize('n', [-1, -4])
def test_is_square_negative(n):
    with pytest.raises(InvalidArgumentError):
        is_square(n)


def test_is_cube_small():
    for n in range(10**5):
        assert is_cube(n) == (reference_cube_root(n) ** 3 == n), n


@given(st.integers(min_value=0, max_value=10**10))
def test_is_cube_near_cubes(root):
    n = root**3
    assert is_cube(n)
    assert root == 0 or not is_cube(n + 1)
    assert root <= 1 or not is_cube(n - 1)


def test_icbrt_small():
    for n in range(10**5):
        assert icbrt(n) == reference_cube_root(n), n
        assert icbrt(-n) == -reference_cube_root(n), n


@given(st.integers(min_value=0, max_value=10**300))
def test_icbrt_matches_reference(n):
    assert icbrt(n) == reference_cube_root(n)
    assert icbrt(-n) == -reference_cube_root(n)


@given(st.integers(min_value=2, max_value=10**200))
def test_is_cube_large(root):
    n = root**3
    assert is_cube(n) and is_cube(-n)
    assert not is_cube(n + 1)
    assert not is_cube(n - 1)


def test_is_cube_large_examples():
    assert is_cube((2**60 + 3) ** 3)
    assert is_cube(10**600)


@pytest.mark.parametrize('n', [-1, -8, -27, -(10**30)])
def test_is_cube_negative(n):
    assert is_cube(n)
    assert not is_cube(n - 1)
