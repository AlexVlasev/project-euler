from collections.abc import Sequence, Mapping, Iterable

from helpers.constants import billion


def two_decimals(number: int | float) -> float:
    return int(100 * number) / 100


def print_time(seconds: float | int, message: str) -> None:
    print(f'{two_decimals(seconds)} sec: {message}')


def pad_left(string: str, length: int, character: str) -> str:
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'


def integer_digits(number: int, base: int = 10) -> list[int]:
    if base == 10:
        return list(map(int, str(number)))
    elif number == 0:
        return [0]
    else:
        digits = []
        while number:
            print(number)
            digits.append(int(number % base))
            number //= base
        return digits[::-1]


def from_digits(digits: Iterable):
    return int("".join(map(str, digits)))


def pyramid_longest_path(pyr: list[list[int]]) -> int:
    L = len(pyr)
    for i in range(1, L):
        pyr[i][0] += pyr[i - 1][0]
        pyr[i][i] += pyr[i - 1][i - 1]
        for j in range(1, i):
            pyr[i][j] += max(pyr[i - 1][j - 1], pyr[i - 1][j])
    return max(pyr[L - 1])


def count_integer_relations(N: int, *args: int) -> int:
    a = args[0]
    if len(args) == 1:
        if N % a == 0:
            return 1
        else:
            return 0
    else:
        tally = 0
        for x in range(N // a + 1):
            tally += count_integer_relations(N - a * x, *args[1:])
        return tally


def IF(cond: bool, if_true, if_false):
    if cond:
        return if_true
    else:
        return if_false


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


def dict_max(dic: dict) -> int | float:
    m = -billion * billion
    for key in dic:
        entry = dic[key]
        if entry > m:
            m = entry
    return m


def num_elements(lis, x):
    return len(list(filter(lambda y: y == x, lis)))


def exp_by_squaring(x, exp, times=0):
    if exp == 0:
        return 1
    elif exp == 1:
        print(times)
        return x
    if exp % 2 == 0:
        return exp_by_squaring(x * x, exp / 2, times + 1)
    elif exp % 2 == 1:
        return x * exp_by_squaring(x * x, (exp - 1) / 2, times + 2)


def collatz(n, length=0):
    if n == 1:
        return length + 1
    elif n > 1:
        if n % 2 == 0:
            return collatz(n / 2, length + 1)
        else:
            return collatz(3 * n + 1, length + 1)
    else:
        print("Error, {}".format(n))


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
                int(str(k) + str(i) + str(k)[::-1]) for k in range(low, high) for i in range(1, 10)
            ]


def gen_palindromes(digits):
    pals = []
    for d in range(1, digits + 1):
        pals.extend(gen_palindromes_d(d))
    return pals


def rotate_number(n):
    sn = str(n)
    return int(sn[1:] + sn[0])


def min_dist(queue, dist, big_num):
    best = big_num
    ind = 0
    for k in range(len(queue)):
        v = queue[k]
        if dist[v] <= best:
            best = dist[v]
            ind = v
        # print("index is {}".format(ind))
    # print("best is {} for {}, index {}".format(best, dist, ind))
    return ind
