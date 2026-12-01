from itertools import permutations


def get_unique_perms(partition):
    unique = set()
    for p in permutations(partition):
        unique.add(tuple(p))
    return list(unique)


def permutations_basic(chars) -> list[str]:
    if len(chars) == 1:
        return chars
    else:
        result = []
        for ch in chars:
            temp = list(chars[:])
            temp.remove(ch)
            perms = permutations_basic(temp)
            for p in perms:
                result.append(p + ch)
        return result


def get_permutations(
    elements: list[object], n, option="default", style="default"
) -> list[tuple[object, ...]] | list[list[object]]:
    if n == 0:
        return [()]

    perms = []
    for k in range(len(elements)):
        num = elements[k]
        lis_copy = list(elements[:])
        lis_copy.remove(num)
        new = get_permutations(lis_copy, n - 1)
        new = tuple(map(lambda x: x + (num,), new))
        perms.extend(new)
    if option == "unique":
        perms = list(set(perms))
    if style == "list":
        perms = list(map(list, perms))
    return perms
