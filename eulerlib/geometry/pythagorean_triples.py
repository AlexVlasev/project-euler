import heapq as hq

from typing import Callable

from eulerlib.errors import InvalidArgumentError
from eulerlib.number_theory.arithmetic import coprimes

Triple = tuple[int, int, int]


def get_triples(triple: Triple | list[int]) -> tuple[Triple, Triple, Triple]:
    """
    Get Pythagorean triples starting from a Pythagorean triple.
    This uses the Pythagorean tree matrices approach. It assumes
    the triple is given in reverse. It outputs reversed triples.
    """
    c, b, a = triple
    a2, b2, c2 = 2 * a, 2 * b, 2 * c
    c3 = 3 * c
    t1 = (-a2 + b2 + c3, -a2 + b + c2, -a + b2 + c2)
    t2 = (a2 - b2 + c3, a2 - b + c2, a - b2 + c2)
    t3 = (a2 + b2 + c3, a2 + b + c2, a + b2 + c2)
    return t1, t2, t3


class PPTIterator:
    """
    This is a Primitive Pythagorean Triple (PPT) iterator implemented using heaps.
    It starts from the smallest PPT (3, 4, 5) and generates triples up to "limit" in c-value.
    Triples are generated in increasing c-value.

    Triples are reversed, (c, b, a), so the heap orders them by c. b is the even leg
    and a the odd one, so b < a is possible.

    There is an optional condition function that makes the iterator only yield triples
    that satisfy the condition. This is useful for problems where triples are required
    to have a certain form.
    """

    def __init__(self, limit: int | float, condition_function: Callable | None = None):
        self.limit = limit
        self.heap: list[Triple] = [(5, 4, 3)]

        if limit < 5:
            raise InvalidArgumentError(
                f'Provided limit {limit} is invalid. Please provide a limit >= 5.'
            )

        if condition_function is None:
            self._next_func = self._default_next_func
        else:
            if not callable(condition_function):
                raise InvalidArgumentError(
                    f'Provided condition function is not a function. Provided type {type(condition_function)}'
                )
            self.condition_function = condition_function
            self._next_func = self._conditional_next_func

    def __iter__(self):
        return self

    def __next__(self) -> Triple:
        return self._next_func()

    def next_triple(self) -> Triple:
        """
        We use a heap to order the triples by size.
        We use the smallest triple (by c-value) to generate more triples.
        This ensures that the triples are generated in ascending order.
        """
        if not self.heap:
            raise StopIteration

        triple = hq.heappop(self.heap)
        for t in get_triples(triple):
            if t[0] <= self.limit:
                hq.heappush(self.heap, t)

        return triple

    def _default_next_func(self) -> Triple:
        return self.next_triple()

    def _conditional_next_func(self) -> Triple:
        """
        We skip triples that do not satisfy the condition
        and yield the first triple that does.
        """
        triple = self.next_triple()
        valid, value = self.condition_function(triple)
        while not valid:
            triple = self.next_triple()
            valid, value = self.condition_function(triple)
        return value


def gen_ppts(goal):
    # returns all the primitive pythagorean triples, guaranteed up to goal
    ppts = []
    m_max = (goal + 3) // 2  # since it's flooring
    for m in range(1, m_max + 1):
        for n in coprimes(m):
            a = m**2 - n**2
            b = 2 * m * n
            c = m**2 + n**2
            if (a < goal and b < goal and c < goal) and ((m - n) % 2 == 1):
                ppts.append([a, b, c])
    return ppts


def gen_pts(goal):
    ppts = gen_ppts(goal)
    triples = []
    for triple in ppts:
        k = 1
        while triple[2] * k < goal:
            a = triple[0] * k
            b = triple[1] * k
            c = triple[2] * k
            triples.append((a, b, c))
            k += 1
    return list(map(list, set(triples)))  # remove duplicates
