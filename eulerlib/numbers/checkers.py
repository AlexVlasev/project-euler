from math import isqrt

from eulerlib.errors import InvalidArgumentError


def is_palindrome(obj: object) -> bool:
    """
    Check if a sequence is a palindrome.
    This accepts int, float and string.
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
    This accepts int, float and string.
    With exact, each of those digits must appear exactly once and nothing else.
    """
    if min_digit > max_digit:
        raise InvalidArgumentError('The provided max_digit is too small')

    if type(obj) not in (int, float, str):
        raise InvalidArgumentError(
            f'The sequence type must be one of int, float or str. {type(obj)} provided.'
        )

    if exact:
        return sorted(str(obj)) == [str(k) for k in range(min_digit, max_digit + 1)]

    digits = set(str(obj))
    for k in range(min_digit, max_digit + 1):
        if str(k) not in digits:
            return False
    return True


def is_square(number: int) -> bool:
    if number < 0:
        raise InvalidArgumentError(f'The number must be nonnegative. {number} provided.')

    root = isqrt(number)
    return root * root == number


# UNUSED: not imported by any solution; kept for reference.


def icbrt(number: int) -> int:
    """
    Integer cube root, rounded towards zero, using Newton's method.
    The initial guess is at least the cube root, so the iteration decreases until it settles.
    """
    if number == 0:
        return 0

    n = abs(number)
    x = 1 << ((n.bit_length() + 2) // 3)
    y = (2 * x + n // (x * x)) // 3
    while y < x:
        x = y
        y = (2 * x + n // (x * x)) // 3
    return x if number > 0 else -x


def is_cube(number: int) -> bool:
    root = icbrt(number)
    return root * root * root == number
