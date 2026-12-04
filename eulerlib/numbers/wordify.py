from string import ascii_lowercase

from eulerlib.errors import InvalidArgumentError

digits = {0: 0, 1: 3, 2: 3, 3: 5, 4: 4, 5: 4, 6: 3, 7: 5, 8: 5, 9: 4}
tens = {2: 6, 3: 6, 4: 5, 5: 5, 6: 5, 7: 7, 8: 6, 9: 6}
teens = {10: 3, 11: 6, 12: 6, 13: 8, 14: 8, 15: 7, 16: 7, 17: 9, 18: 8, 19: 8}


def chars_in_number(n: int) -> int:
    """
    Number of letters in n written out in British English, with "and",
    e.g. 342 is "three hundred and forty-two". Supports 0 <= n < 10000.
    """
    if not 0 <= n < 10000:
        raise InvalidArgumentError(f'Only 0 <= n < 10000 is supported. {n} provided.')

    if n >= 1000:
        r = n % 1000
        chars = digits[n // 1000] + 8  # x thousand
        if 0 < r < 100:
            chars += 3 + chars_in_number(r)  # and ...
        elif r >= 100:
            chars += chars_in_number(r)
        return chars
    elif n >= 100:
        r = n % 100
        if r == 0:
            return digits[n // 100] + 7  # x hundred
        return digits[n // 100] + 7 + 3 + chars_in_number(r)  # x hundred and ...
    elif n >= 20:
        return tens[n // 10] + digits[n % 10]
    elif n >= 10:
        return teens[n]
    return digits[n]


scoring = {letter: index for index, letter in enumerate(ascii_lowercase, start=1)}


def score(string: str) -> int:
    if not isinstance(string, str):
        raise InvalidArgumentError(f'Expected a string. {type(string)} provided.')
    total = 0
    for s in string.lower():
        total += scoring[s]
    return total
