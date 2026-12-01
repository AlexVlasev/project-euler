from eulerlib.decorators import cached_with_stats, debug, debugattr, logged, timed


class counting:
    # Wraps func and counts how often it is really called
    def __init__(self, func):
        self.func = func
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self.func(*args, **kwargs)


def test_cached_with_stats_exposes_cache():
    stats = {}
    inner = counting(lambda n: n * n)
    square = cached_with_stats(stats)(inner)
    assert stats == {}
    assert square(3) == square(3) == 9
    assert inner.calls == 1
    assert stats['cache'] == {(3,): 9}


def test_timed(capsys):
    @timed
    def f(a, b):
        return a * b

    assert f(6, 7) == 42
    assert f.__name__ == 'f'
    out = capsys.readouterr().out
    assert '42' in out
    assert 'Computing f(6, 7) took' in out


def test_logged(capsys):
    @logged
    def f(a, b=0):
        return a + b

    assert f(1, b=2) == 3
    assert f.__name__ == 'f'
    assert capsys.readouterr().out == "f (1,) {'b': 2}\n"


def test_debug_without_and_with_prefix(capsys):
    @debug
    def f(n):
        return n + 1

    @debug(prefix='>> ')
    def g(n):
        return n + 2

    assert f(1) == 2
    assert g(1) == 3
    assert (f.__name__, g.__name__) == ('f', 'g')
    assert capsys.readouterr().out == 'f\n>> g\n'


def test_debugattr(capsys):
    @debugattr
    class A:
        def __init__(self):
            self.x = 1

    assert A().x == 1
    assert 'Get: x' in capsys.readouterr().out
