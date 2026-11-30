from collections.abc import Iterable, Sequence


def cont_frac_coeffs(p: int, q: int) -> list[int]:
    a = []
    while q:
        a.append(p // q)
        p, q = q, p % q
    # print(a)
    # input()
    return a


def convergents(a: Iterable[int]) -> tuple[list[int], list[int]]:
    p = [0, 1]
    q = [1, 0]
    for it in a:
        p.append(p[-1] * it + p[-2])
        q.append(q[-1] * it + q[-2])
    return p, q


def continued_fraction(x: float, length: int = 10) -> list[int]:
    if length == 1:
        return [int(x)]
    else:
        int_part = int(x)
        frac_part = x - int_part
        next = 1.0 / frac_part
        fraction = [int_part]
        fraction.extend(continued_fraction(next, length - 1))
        return fraction


def from_cont_fraction(coeffs: Sequence[int]) -> list[list[int]]:
    L = len(coeffs)
    if L == 0:
        return []
    conv = [[coeffs[0], 1]]  # convergent
    if L >= 2:
        conv.append([coeffs[0] * coeffs[1] + 1, coeffs[1]])
    if L >= 3:
        for k in range(2, L):
            a, r, s = coeffs[k], conv[k - 1], conv[k - 2]
            n, d = a * r[0] + s[0], a * r[1] + s[1]
            conv.append([n, d])
    return conv
