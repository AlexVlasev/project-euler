from itertools import permutations


def get_unique_perms(partition):
    unique = set()
    for p in permutations(partition):
        unique.add(tuple(p))
    return list(unique)


def permutations_basic(chars):
    if len(chars) == 1:
        return chars
    else:
        result = []
        for ch in chars:
            temp = chars[:]
            temp.remove(ch)
            perms = permutations_basic(temp)
            for p in perms:
                result.append(p + ch)
        return result


def get_permutations(lis, n, option="default", style="default"):
    if n == 0:
        return [()]
    else:
        perms = []
        for k in range(len(lis)):
            num = lis[k]
            lis_copy = lis[:]
            lis_copy.remove(num)
            new = get_permutations(lis_copy, n - 1)
            new = map(lambda x: x + (num,), new)
            perms.extend(new)
        if option == "unique":
            perms = list(set(perms))
        if style == "list":
            perms = map(list, perms)
        return perms
