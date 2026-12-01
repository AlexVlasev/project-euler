from typing import Callable
from collections.abc import Sequence
from functools import cache

import numpy as np

from helpers.decorators import cached
from helpers.errors import (
    EmptyItemListError,
    InvalidArgumentError,
    InvalidItemSize,
    ReductionFunctionNotCallableError,
    SizeFunctionNotCallableError,
)

PARTIALS = dict()


PARTITIONS = {0: 1, 1: 1}
PENTAGONALS = {k: k * (3 * k - 1) // 2 for k in range(-20, 20)}
PENTAGONALS.pop(0)


class PartitionsFromList:
    """
    Get the number of partitions of a number given a list of numbers.
    This uses a recursive algorithm without pentagonal numbers.
    """

    def __init__(self, array: Sequence[int]):
        self.array_set = set(array)
        if len(self.array_set) == 0:
            raise Exception("Array supplied to Partitions class must have length > 0")

        self.array = sorted(self.array_set)
        if 0 in self.array_set:
            raise Exception("Zero must not be part of the array")

        self.minimum = min(self.array_set)
        self.maximum = max(self.array_set)

    @cached
    def partition(self, element: int, maximum: int | None = None) -> int:
        # print(element, maximum)
        if maximum is None:
            max_element = self.maximum
        else:
            max_element = maximum
        if element == 0:
            return 1
        if element < self.minimum:
            return 0
        if element == self.minimum:
            return 1

        count = 0
        for a in self.array:
            # print(f'{element} -- {a}')
            if a > element or a > max_element:
                break
            count += self.partition(element - a, a)
        # print(element, maximum, count)
        return count


def get_partitions(number, limit):
    if number == 0:
        return [[]]
    if number == 1:
        return [[1]]

    partitions = []
    for k in range(1, min(limit, number) + 1):
        for part in get_partitions(number - k, k):
            partitions.append([k, *part])
    return partitions


def partitions_partial_cached(target, elements: list):
    # def partitions(target, elements: list):

    if len(elements) == 0:
        if target == 0:
            return 1
        return 0

    if len(elements) == 1:
        if target == elements[0]:
            return 1
        return 0

    if PARTIALS[elements[0]] < target:
        return 0

    count = 0
    for i in range(len(elements)):
        count += partitions_partial_cached(target - elements[i], elements[i + 1 :])
    return count


@cache
def count_partitions(target, elements: tuple):
    # def partitions(target, elements: list):

    if target < 0:
        return 0
    if target == 0:
        return 1
    if sum(elements) < target:
        return 0
    if elements and target == elements[0]:
        if len(elements) > 1 and elements[0] == elements[1]:
            return 1 + count_partitions(target, elements[2:])
        return 1 + count_partitions(target, elements[1:])

    # parts = set()
    count = 0
    e = elements[0]
    els = tuple(elements[1:])
    els_ = els[1:] if els and els[0] == e else els
    count += count_partitions(target, els_)
    count += count_partitions(target - e, els)

    return count


def partitions(n: int) -> int:
    if n < 0:
        return 0

    try:
        return PARTITIONS[n]
    except KeyError:
        s = np.sqrt(1 + 24 * n)
        k = int((-1 - s) / 6.0) - 1
        k_max = int((-1 + s) / 6.0 + 1)
        total = 0
        while k <= k_max:
            if k != 0:
                try:
                    p = PENTAGONALS[k]
                except KeyError:
                    PENTAGONALS[k] = k * (3 * k - 1) // 2
                    p = PENTAGONALS[k]
                parity = 1 if k % 2 == 0 else -1
                total += (-1) * parity * partitions(n - p)
            k += 1
        PARTITIONS[n] = total
        return total


def partition_a_list(elements: list[object], partition: list[int]) -> list[list[object]]:
    parts = []
    k = 0
    if sum(partition) > len(elements):
        return []

    for i in range(len(partition)):
        parts.append(elements[k : k + partition[i]])
        k += partition[i]
    return parts


# ============================================================================
# UNUSED: not imported by any solution; kept for reference.
# Move a function above this line when a solution starts using it.
# ============================================================================


start = {
    0: 1,
    1: 1,
    2: 2,
    3: 3,
    4: 5,
}


@cached
def general_pentagonal_number(k):
    return k * (3 * k - 1) // 2


@cached
def num_partitions(number: int) -> int:
    """
    Generate the number of partitions of a positive integer, with cache
    The algorithm uses generalized pentagonal numbers to speed things up.
    """
    if number in start:
        return start[number]

    k = 0
    count = 0

    while True:
        k += 1

        g1 = general_pentagonal_number(k)
        if g1 > number:
            break

        sign = int((-1) ** (k - 1))
        count += sign * num_partitions(number - g1)

        g2 = general_pentagonal_number(-k)
        if g2 > number:
            continue
        count += sign * num_partitions(number - g2)

    return count


class Partitions:
    """
    This is class for generating more general partitions given a list of items.
    It can produce partitions with or without repetition.

    It works as follows. A list of items is provided at construction. Then these items
    are used to partition a given object. The class picks the largest item in the list
    and "subtracts" it from the object. Then it recursively partitions the remaining
    object until either nothing is left or no partition can be applied. It returns
    all the valid partitions.

    The class is meant to work in a more general way, where custom rules can be applied.
    The size function controls how the items behave in the partition. For that we also
    need a reduction function to help us define what "subtract" means.

    For example, if we are partitioning integers, we can use the defaults. However,
    if we are partitioning a string, the reduction function can be one that removes
    a number of starting characters (based on the list of items). The size function will be
    the length function.

    This is incomplete and buggy still. It's also slow for reasonable inputs.
    """

    def __init__[T](
        self,
        items: list[T],
        with_repetitions: bool,
        size_function: Callable | None = None,
        reduction_function: Callable | None = None,
    ):
        self.__validate_functions(size_function, reduction_function)

        self.size = self._default_size_function
        if size_function:
            self.size = size_function

        self.reduce = self._default_reduction_function
        if reduction_function:
            self.reduce = reduction_function

        self._validate_items(items)
        self.items = items
        self.items.sort(key=lambda item: self.size(item), reverse=True)
        self.length = len(self.items)

        self.with_repetitions = with_repetitions

    def partitions(self, obj, start_index=0, printout=True):
        if printout:
            print(f'\nPartitioning {obj} into parts from {self.items}:\n')
        if start_index >= self.length:
            return []

        size = self.size(obj)

        parts = []
        if self.with_repetitions:
            offset = 0
        else:
            offset = 1

        for index, item in enumerate(self.items[start_index:]):
            if self.size(item) > size:
                continue

            head, tail = self.reduce(obj, item)
            if self.size(tail) == 0:
                parts.append([head])
                continue

            sub_parts = self.partitions(tail, start_index + index + offset, printout=False)
            for part in sub_parts:
                parts.append([head, *part])
        if printout:
            print(f"Found {len(parts)} partitions of {obj}!\n")
        return parts

    def __validate_functions(
        self, size: Callable | None = None, reduction: Callable | None = None
    ) -> None:
        if size is not None:
            if not callable(size) or isinstance(size, type):
                raise SizeFunctionNotCallableError()
            if reduction is None:
                raise InvalidArgumentError(
                    'Reduction function provided but no Size function provided.'
                )

        if reduction is not None:
            if not callable(reduction) or isinstance(size, type):
                raise ReductionFunctionNotCallableError()
            if size is None:
                raise InvalidArgumentError(
                    'Size function provided but no Reduction function provided.'
                )

    def _validate_items[T](self, items: Sequence[T]) -> None:
        if len(items) == 0:
            raise EmptyItemListError("Provided item list is empty.")

        for item in items:
            if self.size(item) > 0:
                continue
            raise InvalidItemSize(
                f"The size of item {item} is {self.size(item)}. The provided size must be positive."
            )

    def _default_size_function(self, item) -> int:
        return int(item)

    def _default_reduction_function(self, obj, item) -> tuple[int, int]:
        return item, obj - item


@cache
def get_partition_tuples_cached(target, elements: tuple):
    # def partitions(target, elements: list):

    if target < 0:
        return set()
    if target == 0:
        return set(tuple())
    if sum(elements) < target:
        return set()
    if elements and target == elements[0]:
        return {(elements[0],)}.union(get_partition_tuples_cached(target, elements[1:]))

    # parts = set()
    count = 0
    parts = []
    e = elements[0]
    els = tuple(elements[1:])
    els_ = els[1:] if els[0] == e else els
    for p in get_partition_tuples_cached(target, els_):
        # parts.add(p)
        parts.append(p)
        count += 1
    for p in get_partition_tuples_cached(target - e, els):
        # parts.add((e, *p))
        parts.append((e, *p))
        count += 1

    return parts


def partition2(n, lis):
    # print(n)
    if n == 0:
        return 1
    elif len(lis) == 0:
        return 0
    else:
        total = 0
        for num in lis:
            new_n = n - num
            if new_n == 0:
                total += 1
            elif new_n > 0:
                total += partition2(new_n, list(filter(lambda x: x <= num, lis)))
        return total
