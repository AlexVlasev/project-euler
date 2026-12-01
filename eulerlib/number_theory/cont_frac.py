from collections.abc import Iterable, Sequence


def cont_frac_coeffs(p: int, q: int) -> list[int]:
    a = []
    while q:
        a.append(p // q)
        p, q = q, p % q
    return a


def convergents(a: Iterable[int]) -> tuple[list[int], list[int]]:
    p = [0, 1]
    q = [1, 0]
    for it in a:
        p.append(p[-1] * it + p[-2])
        q.append(q[-1] * it + q[-2])
    return p, q


def from_cont_fraction(coeffs: Sequence[int]) -> list[list[int]]:
    # Same as convergents, as [p, q] pairs and without the two seed values
    return [list(pair) for pair in zip(*convergents(coeffs))][2:]


# UNUSED: not imported by any solution; kept for reference.


def continued_fraction(x: float, length: int = 10) -> list[int]:
    if length == 1:
        return [int(x)]
    else:
        int_part = int(x)
        frac_part = x - int_part
        if frac_part == 0:
            return [int_part]
        next_x = 1.0 / frac_part
        fraction = [int_part]
        fraction.extend(continued_fraction(next_x, length - 1))
        return fraction
