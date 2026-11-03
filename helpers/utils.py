from helpers.iteration import product
from helpers.constants import billion


def file_lines(filepath: str) -> list[str]:
    with open(filepath, 'r') as infile:
        lines = map(lambda x: x.strip(), infile.readlines())
        return list(lines)


def two_decimals(number: int | float) -> float:
    return int(100 * number) / 100


def print_time(seconds: float | int, message: str) -> None:
    print(f'{two_decimals(seconds)} sec: {message}')


def pad_left(string: str, length: int, character: str) -> str:
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'


def print_answer(problemNumber: int | str, answer: object) -> None:
    print(f'\nP{pad_left(str(problemNumber), 3, "0")}. Answer: {answer}')


def digits(number: int, base: int) -> list[int]:
    if number == 0:
        return [0]
    digits = []
    while number:
        digits.append(int(number % base))
        number //= base
    return digits


def to_tuple(pf: dict):
    return tuple(sorted(pf.items()))


def delimiter(string='=', times=10):
    return string * times


def identity(x):
    return x


def tup_str(tup):
    return ", ".join(map(str, tup))


def func_dict(funcs):
    return {f.__name__: f for f in funcs}


def prod_line(mat, n, x, y, u, v):
    # line starting at x, y in direction u, v in numpy matrix
    line = []
    for k in range(n):
        a = x + k * u
        b = y + k * v
        if a >= 0 and b >= 0:
            line.append(mat[x + k * u, y + k * v])
        else:
            line.append(0)
    return product(line)


def list_to_dict(lis):
    dic = {}
    for item in lis:
        dic[item[0]] = item[1]
    return dic


def dict_to_list(dic):
    lis = []
    for key in dic:
        lis.append([key, dic[key]])
    return lis


def integer_digits(n, b=10):
    if b == 10:
        return list(map(int, str(n)))
    elif n == 0:
        return [0]
    else:
        digits = []
        while n:
            print(n)
            digits.append(int(n % b))
            n //= b
        return digits[::-1]


def from_digits(digits):
    return int("".join(map(str, digits)))


def num_len(n):
    return len(str(n))


def pyramid(txt_file):
    with open(txt_file) as txt:
        pyr = []
        for line in txt.readlines():
            pyr.append(map(int, line[:-1].split(" ")))
        return pyr


def pyramid_longest_path(pyr):
    L = len(pyr)
    for i in range(1, L):
        pyr[i][0] += pyr[i - 1][0]
        pyr[i][i] += pyr[i - 1][i - 1]
        for j in range(1, i):
            pyr[i][j] += max(pyr[i - 1][j - 1], pyr[i - 1][j])
    return max(pyr[L - 1])


def sign(x):
    try:
        return int(abs(x) / x)
    except ZeroDivisionError:
        print("Sign not defined!")
        return 0


def solve_integer_relation(N, *args):
    a = args[0]
    if len(args) == 1:
        if N % a == 0:
            return 1
        else:
            return 0
    else:
        tally = 0
        for x in range(N / a + 1):
            tally += solve_integer_relation(N - a * x, *args[1:])
        return tally


def IF(cond, if_true, if_false):
    if cond:
        return if_true
    else:
        return if_false


def convert_file_to_matrix(file, delimiter=','):
    # assumes the file ends in a new line
    mat = []
    with open(file) as txt:
        for line in txt.readlines():
            mat.append(map(int, filter(lambda x: x != '', line[:-1].split(delimiter))))
    return mat


def mask(n, seq, sym="X"):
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


def dict_max(dic):
    m = -billion * billion
    for key in dic:
        entry = dic[key]
        if entry > m:
            m = entry
    return m


def parity(k):
    if k % 2 == 0:
        return 1
    else:
        return -1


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
        k = digits / 2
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
