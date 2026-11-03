from math import sqrt

from helpers.errors import InvalidArgumentError
from helpers.utils import integer_digits


def is_palindrome(obj: object) -> bool:
    """
    Check if a sequence is a palindrome.
    This accepts
    """
    if type(obj) not in (int, float, str):
        raise InvalidArgumentError(
            f'The sequence type must be one of int, float or str. {type(obj)} provided.'
        )

    string = str(obj)
    for i in range(len(string) // 2):
        if string[i] != string[-1 - i]:
            return False
    return True


def is_pandigital(obj: object, min_digit: int = 0, max_digit: int = 9) -> bool:
    """
    Check to see if a sequence is pandigital, that is
    it includes all digits from min_digit to max_digit.
    This is not limited to
    """
    if min_digit > max_digit:
        raise InvalidArgumentError('The provided max_digit is too small')

    if type(obj) not in (int, float, str):
        raise InvalidArgumentError(
            f'The sequence type must be one of int, float or str. {type(obj)} provided.'
        )

    digits = set(str(obj))
    for k in range(min_digit, max_digit + 1):
        if str(k) not in digits:
            return False
    return True


def is_square(num):
    root = int(sqrt(num))
    r2 = root * root
    if r2 == num or r2 + 2 * root + 1 == num or r2 - 2 * root + 1 == num:
        return True
    return False


def is_cube(num):
    r = int(num ** (1 / 3))
    r2 = r * r
    r3 = r * r2
    if r3 == num or r3 + 3 * r2 + 3 * r + 1 == num or r3 - 3 * r2 + 3 * r - 1 == num:
        return True
    return False


def check_palindrome(n):
    if n == int(str(n)[::-1]):
        return True
    else:
        return False


def is_pandigital2(num, n):
    digits = sorted(integer_digits(num))
    if digits == range(1, n + 1):
        return True
    else:
        return False
