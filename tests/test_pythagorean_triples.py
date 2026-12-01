from math import gcd, isqrt

import pytest

from eulerlib.errors import InvalidArgumentError
from eulerlib.geometry.pythagorean_triples import PPTIterator, gen_ppts, gen_pts, get_triples


def reference_triples(limit: int) -> set[tuple[int, int, int]]:
    # All Pythagorean triples (a, b, c) with a < b and c <= limit
    triples = set()
    for a in range(1, limit):
        for b in range(a + 1, limit):
            c = isqrt(a * a + b * b)
            if c > limit:
                break
            if c * c == a * a + b * b:
                triples.add((a, b, c))
    return triples


def reference_ppts(limit: int) -> set[tuple[int, int, int]]:
    return {t for t in reference_triples(limit) if gcd(t[0], t[1]) == 1}


def normalize(triple) -> tuple[int, int, int]:
    return tuple(sorted(int(x) for x in triple))  # type: ignore[return-value]


def test_get_triples_children_of_root():
    # Triples are reversed: (c, b, a)
    assert sorted(get_triples((5, 4, 3))) == [(13, 12, 5), (17, 8, 15), (29, 20, 21)]


@pytest.mark.parametrize('triple', [(5, 4, 3), (13, 12, 5), (17, 8, 15), (85, 84, 13)])
def test_get_triples_gives_primitive_triples(triple):
    for c, b, a in get_triples(triple):
        assert a * a + b * b == c * c
        assert gcd(a, b) == 1
        assert c > triple[0]


@pytest.mark.parametrize('limit', [5, 6, 25, 100, 500])
def test_ppt_iterator_matches_reference(limit):
    triples = list(PPTIterator(limit))
    assert len(triples) == len(set(triples))
    assert {normalize(t) for t in triples} == reference_ppts(limit)


def test_ppt_iterator_limit_is_inclusive():
    assert list(PPTIterator(5)) == [(5, 4, 3)]
    assert (13, 12, 5) in list(PPTIterator(13))


def test_ppt_iterator_order_and_layout():
    triples = list(PPTIterator(1000))
    assert [t[0] for t in triples] == sorted(t[0] for t in triples)
    for c, b, a in triples:
        assert a * a + b * b == c * c
        # Generated from (5, 4, 3) by the tree: b is the even leg, a the odd one
        assert b % 2 == 0 and a % 2 == 1


def test_ppt_iterator_condition_function():
    def even_leg_multiple_of_12(triple):
        return triple[1] % 12 == 0, triple[1]

    got = list(PPTIterator(300, condition_function=even_leg_multiple_of_12))
    expected = [t[1] for t in PPTIterator(300) if t[1] % 12 == 0]
    assert got == expected


def test_ppt_iterator_invalid_arguments():
    with pytest.raises(InvalidArgumentError):
        PPTIterator(4)
    with pytest.raises(InvalidArgumentError):
        PPTIterator(100, condition_function=5)  # type: ignore[arg-type]


@pytest.mark.parametrize('goal', [1, 5, 6, 26, 100, 300])
def test_gen_ppts_matches_reference(goal):
    ppts = gen_ppts(goal)
    for a, b, c in ppts:
        assert a * a + b * b == c * c
        assert b % 2 == 0
    assert len(ppts) == len({normalize(t) for t in ppts})
    assert {normalize(t) for t in ppts} == reference_ppts(goal - 1)


@pytest.mark.parametrize('goal', [1, 5, 6, 26, 100, 300])
def test_gen_pts_matches_reference(goal):
    pts = gen_pts(goal)
    assert len(pts) == len({normalize(t) for t in pts})
    assert {normalize(t) for t in pts} == reference_triples(goal - 1)


def test_gen_pts_keeps_layout():
    for a, b, c in gen_pts(200):
        assert a * a + b * b == c * c
