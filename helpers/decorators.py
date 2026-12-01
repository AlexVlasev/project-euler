import time
from typing import Callable, Any
from functools import partial, wraps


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


def timed(func: Callable) -> Callable:
    @wraps(func)
    def timed_func(*args, **kwargs):
        print('=' * 90)
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        diff = end - start
        print(result)
        print('=' * 90)
        arg_string = ', '.join(map(str, args))
        print(f'Computing {func.__name__}({arg_string}) took {diff:.4} seconds')
        return result

    return timed_func


def logged(func: Callable) -> Callable:
    @wraps(func)
    def new_func(*args, **kwargs):
        result = func(*args, **kwargs)
        print(func.__name__, args, kwargs)
        return result

    return new_func


def debugged(prefix: str = '') -> Callable:
    def decorate(func):
        msg = prefix + func.__name__

        @wraps(func)
        def new_func(*args, **kwargs):
            print(msg)
            return func(*args, **kwargs)

        return new_func

    return decorate


def debug(func: Callable | None = None, prefix: str = '') -> Callable:
    # Here is a version that doesn't use double function calls. David Beazley
    if func is None:
        return partial(debug, prefix=prefix)
    msg = prefix + func.__name__

    @wraps(func)
    def new_func(*args, **kwargs):
        print(msg)
        return func(*args, **kwargs)

    return new_func


def debugattr(cls: type) -> type:
    # Rewrties the class's getattribute method to print its names when executed
    orig_getattribute = cls.__getattribute__

    def __getattribute__(name: str) -> Any:
        print("Get:", name)
        return orig_getattribute(name)

    cls.__getattribute__ = __getattribute__
    return cls
