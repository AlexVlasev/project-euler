from functools import reduce
from itertools import chain, combinations
from typing import Callable
from collections.abc import Iterable, Iterator, Sequence


def product(iterable: Iterable[int], mod: int | None = None) -> int:
    """
    Multiply a sequence of numbers with optional modding.
    """
    prod = 1
    if mod:
        for x in iterable:
            prod = (prod * x) % mod
    else:
        for x in iterable:
            prod *= x
    return prod


def subsets[T](iterable: Iterable[T]) -> list[list[T]]:
    """
    Obtain the subsets (as lists) of an iterable.
    The items are assumed to be different.
    """
    result: list[list[T]] = [[]]
    for e in iterable:
        result += [[*s, e] for s in result]
    return result


def powerset[T](iterable: Iterable[T]) -> Iterator[tuple[T, ...]]:
    """
    Obtain the subsets of an iterable as an iterator to save memory
    """
    s = list(iterable)
    return chain.from_iterable(combinations(s, r) for r in range(len(s) + 1))


def sum_aitken(next_term_function: Callable) -> float | None:
    """
    Implementation from Wikipedia.
    """
    x0 = 0
    tolerance = pow(10, -12)  # desired precision
    epsilon = pow(10, -16)  # min division number

    max_iterations = 20
    for _ in range(1, max_iterations + 1):
        x1 = next_term_function(x0)
        x2 = next_term_function(x1)

        denominator = (x2 - x1) - (x1 - x0)
        if abs(denominator) < epsilon:
            print('WARNING: denominator is too small')
            break

        x = x2 - (x2 - x1) ** 2 / denominator
        if abs(x - x2) < tolerance:
            print("The fixed point is ", x)
            return x

        x0 = x

    print("Warning: Not able to find solution to within the desired tolerance of ", tolerance)
    print("The last computed extrapolate was ", x)


def windows(string: str, length: int) -> list[str]:
    L = len(string)
    result = ["" for _ in range(L - length + 1)]
    for k in range(L - length + 1):
        result[k] = string[k : k + length]
    return result


def complement(list1: Iterable[object], list2: Iterable[object]) -> list[object]:
    # Assumes unique elements
    return [x for x in list2 if x not in list1]


def sign(x):
    try:
        return int(abs(x) / x)
    except ZeroDivisionError:
        print("Sign not defined!")
        return 0


def newton_bisection(
    func: Callable,
    left_guess: float,
    right_guess: float,
    max_iterations: int = 10,
    tolerance: float = 0.1,
) -> float | None:
    k = 1
    a = float(left_guess)
    b = float(right_guess)
    while k <= max_iterations:
        c = (a + b) / 2
        if func(c) == 0.0 or (b - a) / 2 < tolerance:
            return c
        k += 1
        if sign(func(c)) == sign(func(a)):
            a = c
        else:
            b = c


def cart_prod(lis_a: list, lis_b: list) -> list:
    if type(lis_a[0]) == list:
        cart = []
        for a in lis_a:
            for b in lis_b:
                c = a[:]
                c.append(b)
                cart.append(c)
        return cart

    cart = []
    for a in lis_a:
        for b in lis_b:
            cart.append([a, b])
    return cart


def cartesian_product(*lists: list) -> list:
    return reduce(cart_prod, lists)


def differences(lis: Sequence[float]) -> Sequence[float]:
    if len(lis) > 1:
        diffs = []
        for k in range(len(lis) - 1):
            diffs.append(lis[k + 1] - lis[k])
        return diffs
    else:
        return lis


def pad_list(lis: list[int], length: int) -> list:
    new = [0 for _ in range(length - len(lis))]
    new.extend(lis)
    return new
