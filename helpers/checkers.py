from math import sqrt

from helpers.errors import InvalidArgumentError
from helpers.digits import integer_digits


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


def is_pandigital(obj: object, min_digit: int = 0, max_digit: int = 9, exact: bool = False) -> bool:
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


def is_pandigital2(number: int, max_digit: int) -> bool:
    """When each digit needs to be seen exactly once"""
    digits = sorted(integer_digits(number))
    return digits == list(range(1, max_digit + 1))


def is_square(number: int) -> bool:
    root = int(sqrt(number))
    root2 = root * root
    if root2 == number or root2 + 2 * root + 1 == number or root2 - 2 * root + 1 == number:
        return True
    return False


def is_cube(number: int) -> bool:
    root = int(number ** (1 / 3))
    root2 = root * root
    root3 = root * root2
    base = root3 + 3 * root
    other = 3 * root2 + 1
    if root3 == number or base + other == number or base - other == number:
        return True
    return False
