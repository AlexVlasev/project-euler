from helpers.decorators import cached
from helpers.number_theory import is_prime2


@cached
def next_batch(x):
    n = len(str(x))
    nums = [k * 10**n + x for k in range(1, 10)]
    return list(filter(lambda x: is_prime2(x, 10), nums))


if __name__ == '__main__':
    nums = [1]
    while True:
        input("The current length is {0}".format(len(nums)))
        print(nums)
        nums = [y for x in nums for y in next_batch(x)]
