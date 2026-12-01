from collections.abc import Iterable


def integer_digits(number: int, base: int = 10) -> list[int]:
    if base == 10:
        return list(map(int, str(number)))
    elif number == 0:
        return [0]
    else:
        digits = []
        while number:
            digits.append(int(number % base))
            number //= base
        return digits[::-1]


def from_digits(digits: Iterable):
    return int("".join(map(str, digits)))


def rotate_number(n):
    sn = str(n)
    return int(sn[1:] + sn[0])


def mask(n: int, seq: str, sym: str = "X") -> str:
    digits = integer_digits(n)
    L = len(digits)
    string = seq.rjust(L, "0")
    masked = ""
    for k in range(L):
        if string[k] == "1":
            masked += sym
        else:
            masked += str(digits[k])
    return masked


def gen_palindromes_d(digits):
    if digits <= 0:
        return []
    if digits == 1:
        return range(1, 10)
    else:
        k = digits // 2
        low = 10 ** (k - 1)
        high = 10 * low
        if digits % 2 == 0:
            return [int(str(k) + str(k)[::-1]) for k in range(low, high)]
        else:
            return [
                int(str(k) + str(i) + str(k)[::-1]) for k in range(low, high) for i in range(10)
            ]


def gen_palindromes(digits):
    pals = []
    for d in range(1, digits + 1):
        pals.extend(gen_palindromes_d(d))
    return pals
