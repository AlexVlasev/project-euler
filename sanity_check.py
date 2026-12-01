from eulerlib.errors import InvalidArgumentError


def checkCheckers():
    from eulerlib.numbers.checkers import is_palindrome, is_pandigital

    assert not is_palindrome(-121)
    assert is_palindrome('-1--1-')
    assert is_palindrome('-1-1-')
    assert is_palindrome('')

    assert not is_pandigital('1234')
    try:
        assert not is_pandigital('', min_digit=0, max_digit=-1)
    except InvalidArgumentError:
        pass
    assert is_pandigital('-1234567', min_digit=1, max_digit=6)
    assert is_pandigital(123.4567809)


def checkPythagoreanTriples():
    from eulerlib.geometry.pythagorean_triples import PPTIterator

    def condition(triple):
        c, _, _ = triple
        return c > 98000, triple

    iterator = PPTIterator(100000, condition_function=condition)
    for t in iterator:
        print(t)

    for condition in [1, [], {}, IndexError]:
        try:
            iterator = PPTIterator(100000, condition_function=condition)
        except InvalidArgumentError:
            pass


def checkNumberTheory():
    from eulerlib.number_theory.factorization import get_factorizations
    from eulerlib.iteration import product

    factorizations = get_factorizations(1000)
    for n, factors in enumerate(factorizations):
        nn = product(pow(prime, power) for prime, power in factors.items())
        if n > 0 and n != nn:
            print(n, nn, factors)


def checkPartitionFunction():
    from eulerlib.combinatorics.partitions import Partitions

    partitions_class = Partitions([1, 2], True)
    parts = partitions_class.partitions(5)
    for p in parts:
        print(p)

    partitions_class = Partitions([1, 2, 3, 5], True)
    parts = partitions_class.partitions(10)
    for p in parts:
        print(p)


checkCheckers()
checkPythagoreanTriples()
checkNumberTheory()
checkPartitionFunction()

print('\nSUCCESS!')
