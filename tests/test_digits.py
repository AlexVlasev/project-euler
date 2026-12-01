import pytest
from hypothesis import given, strategies as st

from eulerlib.numbers.digits import (
    from_digits,
    gen_palindromes,
    gen_palindromes_d,
    integer_digits,
    mask,
    rotate_number,
)


def reference_digits(n: int, base: int) -> list[int]:
    digits = []
    while True:
        n, d = divmod(n, base)
        digits.append(d)
        if n == 0:
            return digits[::-1]


def is_palindrome(n: int) -> bool:
    return str(n) == str(n)[::-1]


naturals = st.integers(min_value=0, max_value=10**30)


@given(naturals)
def test_integer_digits(n):
    assert integer_digits(n) == reference_digits(n, 10)


@pytest.mark.parametrize('base', [2, 3, 7, 16])
@given(naturals)
def test_integer_digits_other_bases(base, n):
    assert integer_digits(n, base) == reference_digits(n, base)


def test_integer_digits_other_base_prints_nothing(capsys):
    integer_digits(1000, 2)
    assert capsys.readouterr().out == ''


@given(naturals)
def test_from_digits(n):
    assert from_digits(reference_digits(n, 10)) == n


@given(st.integers(min_value=10, max_value=10**12))
def test_rotate_number(n):
    s = str(n)
    assert rotate_number(n) == int(s[1:] + s[0])


@pytest.mark.parametrize(
    'n, seq, expected', [(56003, '00111', '56XXX'), (12, '1', '1X'), (12345, '10101', 'X2X4X')]
)
def test_mask(n, seq, expected):
    assert mask(n, seq) == expected


@pytest.mark.parametrize('digits', range(1, 6))
def test_gen_palindromes_d(digits):
    expected = [n for n in range(10 ** (digits - 1), 10**digits) if is_palindrome(n)]
    assert sorted(gen_palindromes_d(digits)) == expected


def test_gen_palindromes_d_no_digits():
    assert list(gen_palindromes_d(0)) == []


@pytest.mark.parametrize('digits', range(1, 6))
def test_gen_palindromes(digits):
    expected = [n for n in range(1, 10**digits) if is_palindrome(n)]
    assert sorted(gen_palindromes(digits)) == expected
