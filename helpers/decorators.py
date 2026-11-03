import time
from functools import partial, wraps
from typing import Callable

from helpers.utils import delimiter, tup_str



def cached(func: Callable) -> Callable:
    cache = dict()

    def cached_function(*args):
        if args in cache:
            return cache[args]
        else:
            result = func(*args)
            cache[args] = result
            return result

    return cached_function


def cached_with_stats(stats_obj: dict) -> Callable:
    def cached(func: Callable):
        cache = dict()

        def cached_function(*args) -> Callable:
            stats_obj['cache'] = cache
            if args in cache:
                return cache[args]
            else:
                result = func(*args)
                cache[args] = result
                return result

        return cached_function

    return cached


def timed(func):
    @wraps(func)
    def timed_func(*args, **kwargs):
        print(delimiter('=', 90))
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        diff = end - start
        print(result)
        print(delimiter('=', 90))
        print("Computing {}({}) took {:.4} seconds".format(func.__name__, tup_str(args), diff))
        return result

    return timed_func


def logged(func):
    @wraps(func)
    def new_func(*args, **kwargs):
        result = func(*args, **kwargs)
        print(func.__name__, args, kwargs)
        return result

    return new_func


def accepts(*types):
    def check_accepts(func):
        assert len(types) == func.func_code.co_argcount, "Improper number of arguments"

        @wraps(func)
        def new_func(*args, **kwargs):
            for a, t in zip(args, types):
                assert isinstance(a, t), "Argument {} does not match {}".format(a, t)
            return func(*args, **kwargs)

        return new_func

    return check_accepts


def returns(rtype):
    def check_returns(func):
        @wraps(func)
        def new_func(*args, **kwargs):
            result = func(*args, **kwargs)
            assert isinstance(result, rtype), "Return value {} does not match {}".format(
                result, rtype
            )
            return result

        return new_func

    return check_returns


def debugged(prefix=''):
    def decorate(func):
        msg = prefix + func.__name__

        @wraps(func)
        def new_func(*args, **kwargs):
            print(msg)
            return func(*args, **kwargs)

        return new_func

    return decorate


def debug(func=None, prefix=''):
    # Here is a version that doesn't use double function calls. David Beazley
    if func is None:
        return partial(debug, prefix=prefix)
    msg = prefix + func.__name__

    @wraps(func)
    def new_func(*args, **kwargs):
        print(msg)
        return func(*args, **kwargs)

    return new_func


def debugattr(cls):
    # Rewrties the class's getattribute method to print(the names when executed.)
    orig_getattribute = cls.__getattribute__

    def __getattribute__(self, name):
        print("Get:", name)
        return orig_getattribute(self, name)

    cls.__getattribute__ = __getattribute__
    return cls


# Fibonacci period modulo m pseudocode
# def fibonacci_period(m):
#     if m==1:
#         return 1
#     if m is prime:
#         let p=m
#         if p==2: return 3
#         if p==5: return 20
#         if p equiv to 1 (mod 10) or p equiv 9 (mod 10):
#             D = the set of even divisors of p-1
#         else:
#             D = the set of divisors of 2p+2 that are not divisors of p+1
#         find the least d in D such that Ud equiv to I(modp) (of course, use modular exponentiation)
#         if Ud equiv to I(modp2):
#             print(p, exit program, publish a paper - you found a Wall-Sun-Sun prime!)
#         return d
#     else:
#         factor m as m = p1**a1...pn**an
#         return lcm(p1**(e1-1)*pi(p1)...)

