from math import gcd

from helpers.vector import Vector
from helpers.cont_frac import cont_frac_coeffs, convergents

BIG = 10**20

u, v = Vector(-634061, 7256527, 51034179551824), Vector(5451345, 10947697, 27019957959298)
# u, v = Vector(-423, 4841, 61192712), Vector(-16377, 187427, 91726117848)
# u, v = Vector(-439251, 7325813, 1519968928764), Vector(2270355, 12538567, 29598175385728)


def get_func(u, v):
    def func(p, q):
        return (u + p * v * (1 / q)).mag_manhattan()

    return func


def get_f(u, v):
    return lambda p: (p[0] * u + p[1] * v).mag_manhattan()


def get_nonzero(points):
    return list(filter(lambda p: p != (0, 0), points))


def descent(func, start, step_limit=None):
    point = start
    best = func(point)
    count = 0
    pairs = get_nonzero([(da, db) for da in range(-1, 2) for db in range(-1, 2)])
    while True:
        neighbors = get_nonzero([(point[0] + da, point[1] + db) for da, db in pairs])
        improved = False
        for n in neighbors:
            if n == point:
                continue
            new_best = func(n)
            if new_best < best:
                improved = True
                # print(f'New best found at {n}: {new_best}, step {count}')
                point = n
                best = new_best
                # break
        count += 1
        if step_limit and count > step_limit:
            break
        if not improved:
            # print(f'No improvement after {count} steps, break')
            break

        # if count > 200:
        #     # print('Limit reached, exiting loop')
        #     break

    return best, point


def find_slope(u, v):
    func = get_func(u, v)
    best = 10**20

    best_p = 0
    q = 1
    for index in range(30):
        new_best_p = best_p
        for k in range(best_p - 20, best_p + 20):
            res = func(k, q)
            # print(res)
            if res < best:
                best = res
                new_best_p = k

        if index > 5 and str(abs(best_p)) in str(abs(new_best_p)):
            # print('stabilized at', new_best_p, q, new_best_p/q)
            best_p = new_best_p
            break
        best_p = new_best_p
        g = gcd(best_p, q)
        # print(best_p, best, best_p//g, q//g)
        best_p *= 10
        q *= 10
    # print(best_p, q)
    return best_p, q


def optimize(u, v, p, q, limit, limit_2):
    best_pair = (0, 0)
    best = min(u.mag_manhattan(), v.mag_manhattan())
    decrease = 1

    def func(a, b):
        return (a * u + b * v).mag_manhattan()

    for a in range(1, limit):
        est = int(p * a / q)
        for delta in range(-limit_2, limit_2 + 1):
            b = est + delta
            if a == 0 and b == 0:
                continue
            value = func(a, b)
            if value < best:
                decrease = value / best
                best_pair = (a, b)
                # print(f'Found better at {best_pair}: {value} down by {100*(1-decrease):.1f} %')
                best = value
    return best, best_pair


def optimize_cont_fast(u, v):
    def func(p):
        return (p[1] * u - p[0] * v).mag_manhattan()

    best = BIG
    best_pair = (0, 0)

    x, d = find_minimum(u, v)
    x = -int(x * d)

    p1, p2 = 0, 1
    q1, q2 = 1, 0

    while d:
        a = x // d
        x, d = d, x % d
        p1, p2 = p2, p1 + a * p2
        q1, q2 = q2, q1 + a * q2

        new_best = func((p2, q2))
        if new_best < best:
            best = new_best
            best_pair = (p2, q2)

    best_pair = (best_pair[1], -best_pair[0])
    return best, best_pair


def optimize_cont(u, v):
    x, d = find_minimum(u, v)
    array = cont_frac_coeffs(-int(x * d), d)
    ps, qs = convergents(array)
    mini = min(zip(ps, qs), key=lambda p: (p[1] * u - p[0] * v).mag_manhattan())
    mini = (mini[1], -mini[0])
    return get_f(u, v)(mini), mini


def find_best_cont(u, v):
    best, best_pair = optimize_cont_fast(u, v)
    new_best, new_best_pair = optimize_cont_fast(v, u)

    if new_best < best:
        best, best_pair = new_best, new_best_pair

    return best, best_pair


def find_best(u, v, limit, limit_2):
    best_p, q = find_slope(u, v)
    best, best_pair = optimize(u, v, best_p, q, limit, limit_2)

    best_p, q = find_slope(v, u)
    new_best, new_best_pair = optimize(v, u, best_p, q, limit, limit_2)

    if new_best < best:
        best, best_pair = new_best, new_best_pair

    return best, best_pair


def guess(func, init_x, delta, u, v):
    init_y = func(init_x)
    slope = (init_y - func(init_x - delta)) / delta
    try:
        return -init_y / slope + init_x
    except ZeroDivisionError:
        print('Encountered zero division for the following vectors:')
        print(f'Params: {init_x}, {delta}')
        print(u)
        print(v)
        return init_x - delta / 2


def find_minimum(u, v):
    def func(k):
        return (u + k * v).mag_manhattan()

    guesses = [guess(func, x_init, 3, u, v) for x_init in [101, 231]]
    # guesses = [guess(func, x_init, 3, u, v) for x_init in [-99, 101, 231]]
    initial = sum(guesses) / len(guesses)
    # print(u, v)
    # print(initial)

    # a, b = sum(u.values), sum(v.values)
    # initial = -a/b
    # print(initial)

    best = BIG
    # best_k = 0
    best_k = initial
    # denom = 1
    denom = 1

    count = 0
    fault_count = 0
    while True:
        improved = False
        # if count > 15:
        #     break
        for x in range(-12, 13):
            x_value = best_k + x / denom
            y_value = func(x_value)
            if y_value < best:
                improved = True
                fault_count = 0
                best = y_value
                best_k = x_value
        # print(best)
        if not improved:
            fault_count += 1
            # print('no improve')
        if fault_count > 10:
            # print('BREAK')
            break
        count += 1
        denom *= 10
    # input()

    # print(best_k)
    # input()
    return best_k, denom


if __name__ == '__main__':
    u, v = Vector(-423, 4841, 61192712), Vector(-16377, 187427, 91726117848)
    u, v = Vector(-11, 125, 40826), Vector(-1, 3, 28)
    u, v = Vector(5000003, 4999999, 49999995000000), Vector(5000001, 5000001, 10000002)
    print(optimize_cont_fast(u, v))

    estimated = 316558047102073628
    estimated = 316558047002627270
    bad_value = 49999984999998
    good_value = 49999984999998

    # for x, y in zip(u.values, v.values):
    #     g = gcd(x, y)
    #     print(x, y, g)
    #     print(x//g, y//g)
    #     print(-x/y, -y/x)

    # print()
    # a = 0
    # b = 0
    # for x, y in zip(u.values, v.values):
    #     m = (x*x + y*y) ** (1/2)
    #     a += x
    #     b += y
    # print(a, b, a/b)
