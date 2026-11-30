import gc
import os
import heapq as hq

from typing import Callable, Iterator, Tuple
from collections.abc import Sequence

import psutil
import numpy as np

from helpers.errors import InvalidArgumentError
from helpers.number_theory import coprimes

Triple = tuple[int, int, int]

mat_A = np.asarray([[1, -2, 2], [2, -1, 2], [2, -2, 3]], dtype=int)
mat_B = np.asarray([[1, 2, 2], [2, 1, 2], [2, 2, 3]], dtype=int)
mat_C = np.asarray([[-1, 2, 2], [-2, 1, 2], [-2, 2, 3]], dtype=int)
mats = [mat_A, mat_B, mat_C]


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

    There is an optional condition function that makes the iterator only yield triples
    that satisfy the condition. This is useful for problems where triples are required
    to have a certain form.
    """

    def __init__(self, limit: int | float, condition_function: Callable | None = None):
        self.limit = limit
        self.heap: list[Triple] = [(5, 4, 3)]

        if limit < 5:
            raise InvalidArgumentError(
                f'Provided limit {limit}is invalid. Please provide a limit >= 5.'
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
        if not self.heap:
            raise StopIteration

        """
        We use a heap to order the triples by size.
        We use the smallest triple (by c-value) to generate more triples.
        This ensures that the triples are generated in ascending order.
        """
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


class Heap:
    def __init__(self, values):
        self.heap = values
        hq.heapify(self.heap)

    def pop(self):
        return hq.heappop(self.heap)

    def push(self, value):
        hq.heappush(self.heap, value)

    def smallest(self):
        return hq.nsmallest(1, self.heap)[0]

    def __len__(self):
        return len(self.heap)

    def __str__(self):
        return str(self.heap)


class PPTIterator2:
    def __init__(self, limit: int):
        self.limit = limit
        self.heap = Heap([(5, 4, 3)])  # Add initial depth of 0
        self.count = 0  # Keep track of how many triples we've generated

    def __iter__(self):
        return self

    def __next__(self):
        if not self.heap:
            raise StopIteration

        return_triple = self.heap.pop()
        self.count += 1

        for triple in get_triples(return_triple):
            if triple[0] <= self.limit:
                self.heap.push(triple)

        return return_triple[:3]


class PPTIterator3:
    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.heap = Heap([(5, 4, 3, 0)])  # Add initial depth of 0
        self.max_length = 1
        self.max_depth = 0  # Track maximum depth
        self.min_depth = float('inf')  # Initialize to infinity
        self.count = 0  # Keep track of how many triples we've generated

    def __iter__(self) -> Iterator[Tuple[int, int, int]]:
        return self

    def __next__(self):
        if not self.heap:
            raise StopIteration

        return_triple = self.heap.pop()
        self.max_depth = max(self.max_depth, return_triple[3])  # Update max depth
        self.count += 1  # Increment count of generated triples

        for triple in get_triples(return_triple):
            if triple[0] <= self.limit:
                self.heap.push(triple)
            if triple[0] >= self.limit:  # Changed condition to >= instead of ==
                self.min_depth = min(self.min_depth, triple[3])
        self.max_length = max(self.max_length, len(self.heap))

        return return_triple[:3]  # Return only the numbers, not the depth


def format_number(n: int) -> str:
    """Format large numbers with K, M, B, T suffixes.

    Uses a more sophisticated approach with a list of suffixes and corresponding divisors.
    Handles numbers up to trillions with consistent decimal formatting.
    """
    suffixes = [(1_000_000_000_000, 'T'), (1_000_000_000, 'B'), (1_000_000, 'M'), (1_000, 'K')]

    for divisor, suffix in suffixes:
        if n >= divisor:
            # Use proper rounding and handle edge cases
            value = n / divisor
            # Remove .0 for whole numbers
            formatted = f"{value:.1f}".rstrip('0').rstrip('.')
            return f"{formatted} {suffix}"

    return str(n)


def get_memory_usage():
    """Get more accurate memory usage by forcing garbage collection first."""
    gc.collect()  # Force garbage collection
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024  # Return in MB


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
        while triple[0] * k < goal:
            a = triple[0] * k
            b = triple[1] * k
            c = triple[2] * k
            triples.append((a, b, c))
            k += 1
    return list(map(list, set(triples)))  # remove duplicates


def primitive_iteration(lis, mat, cutoff=0):
    new_lis = map(lambda x: np.dot(mat, x), lis)
    if cutoff > 0:
        return filter(lambda x: max(x) < cutoff, new_lis)
    else:
        return new_lis


# @timed
def primitive_pts(iterations=0, cutoff=0, sum_cut=False):
    # print("Starting to find the PPTs")
    triples = [[np.asarray([3, 4, 5], dtype=int)]]

    if iterations > 0:
        for k in range(iterations):
            triples.append([])
            for mat in mats:
                triples[k + 1].extend(primitive_iteration(triples[k], mat, cutoff=cutoff))

    elif iterations == 0 and cutoff > 0:
        done = False
        k = 0
        lengths = []
        while not done:
            triples.append([])
            for mat in mats:
                triples[k + 1].extend(primitive_iteration(triples[k], mat, cutoff=cutoff))
            lengths.append(len(triples[k]))
            # print(len(triples[k]))
            if len(triples[k]) == 0:
                done = True
            k += 1
        # print(len(lengths), ':', lengths)
    triples = [sorted(list(x)) for y in triples for x in y]
    triples = [map(int, x) for x in triples]
    if sum_cut:
        return list(filter(lambda x: sum(list(x)) < cutoff, triples))
    else:
        return triples


def regular_pts(iterations=0, cutoff=0, sum_cut=False):
    ppts = primitive_pts(iterations, cutoff, sum_cut)
    # print("Finding the regular PTs")
    triples = []
    for triple in ppts:
        k = 1
        tr = triple
        while min(tr) * k < cutoff:
            a = triple[0] * k
            b = triple[1] * k
            c = triple[2] * k
            tr = (triple[0] * k, triple[1] * k, triple[2] * k)
            triples.append(tr)
            k += 1
    # print("Done finding the regular PTs")
    pts = map(list, set(triples))  # remove duplicates
    if sum_cut:
        return filter(lambda x: sum(x) < cutoff, pts)
    else:
        return pts
