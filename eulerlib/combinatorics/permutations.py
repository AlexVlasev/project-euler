from collections.abc import Iterable
from itertools import permutations


def get_unique_perms[T](partition: Iterable[T]) -> list[tuple[T, ...]]:
    return list(set(permutations(partition)))


def permutations_basic(chars: str) -> list[str]:
    return [''.join(p) for p in permutations(chars)]


def get_permutations[T](
    elements: Iterable[T],
    n: int,
    option: str = "default",
    style: str = "default",
) -> list[tuple[T, ...]] | list[list[T]]:
    perms = list(permutations(elements, n))
    if option == "unique":
        perms = list(set(perms))
    if style == "list":
        return list(map(list, perms))
    return perms
