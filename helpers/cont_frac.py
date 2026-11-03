def cont_frac_coeffs(p, q):
    a = []
    while q:
        a.append(p // q)
        p, q = q, p % q
    # print(a)
    # input()
    return a


def convergents(a):
    p = [0, 1]
    q = [1, 0]
    for it in a:
        p.append(p[-1] * it + p[-2])
        q.append(q[-1] * it + q[-2])
    return p, q


def continued_fraction(x, length=10):
    if length == 1:
        return [int(x)]
    else:
        int_part = int(x)
        frac_part = x - int_part
        next = 1.0 / frac_part
        fraction = [int_part]
        fraction.extend(continued_fraction(next, length - 1))
        return fraction


def from_cont_fraction(lis):
    L = len(lis)
    if L == 0:
        return lis
    elif L >= 1:
        conv = [[lis[0], 1]]  # convergent
        if L >= 2:
            conv.append([lis[0] * lis[1] + 1, lis[1]])
            if L >= 3:
                for k in range(2, L):
                    a, r, s = lis[k], conv[k - 1], conv[k - 2]
                    n, d = a * r[0] + s[0], a * r[1] + s[1]
                    conv.append([n, d])
        return conv
