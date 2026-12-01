def two_decimals(number: int | float) -> float:
    return int(100 * number) / 100


def print_time(seconds: float | int, message: str) -> None:
    print(f'{two_decimals(seconds)} sec: {message}')


def pad_left(string: str | int, length: int, character: str) -> str:
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'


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


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================


def exp_by_squaring(x, exp, times=0):
    if exp == 0:
        return 1
    elif exp == 1:
        print(times)
        return x
    if exp % 2 == 0:
        return exp_by_squaring(x * x, exp // 2, times + 1)
    elif exp % 2 == 1:
        return x * exp_by_squaring(x * x, (exp - 1) // 2, times + 2)
