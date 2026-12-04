import pytest
from hypothesis import given, strategies as st

from eulerlib.errors import InvalidArgumentError
from eulerlib.numbers.wordify import chars_in_number, score

ONES = 'zero one two three four five six seven eight nine'.split()
TEENS = 'ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()


def words(n: int) -> str:
    # British English: "three hundred and forty-two", "one thousand"
    if n < 10:
        return ONES[n]
    if n < 20:
        return TEENS[n - 10]
    if n < 100:
        return TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')
    if n < 1000:
        rest = n % 100
        return ONES[n // 100] + ' hundred' + (' and ' + words(rest) if rest else '')
    rest = n % 1000
    joiner = ' and ' if 0 < rest < 100 else ' '
    return words(n // 1000) + ' thousand' + (joiner + words(rest) if rest else '')


def letters(n: int) -> int:
    return sum(c.isalpha() for c in words(n))


def test_reference_examples():
    assert words(342) == 'three hundred and forty-two'
    assert letters(342) == 23
    assert letters(115) == 20


def test_characters2_matches_reference():
    assert [chars_in_number(n) for n in range(10000)] == [0] + [letters(n) for n in range(1, 10000)]


def test_characters2_total_up_to_1000():
    assert sum(chars_in_number(n) for n in range(1, 1001)) == sum(
        letters(n) for n in range(1, 1001)
    )


@pytest.mark.parametrize(
    'n, expected', [(2000, 11), (1100, 21), (3100, 23), (1001, 17), (1000, 11)]
)
def test_characters2_thousands(n, expected):
    assert chars_in_number(n) == letters(n) == expected


@pytest.mark.parametrize('n', [-1, 10000, 12000])
def test_characters2_out_of_range(n):
    with pytest.raises(InvalidArgumentError):
        chars_in_number(n)


@given(st.text(alphabet='abcdefghijklmnopqrstuvwxyz', max_size=20))
def test_score(word):
    assert score(word) == sum(ord(c) - ord('a') + 1 for c in word)


def test_score_examples():
    assert score('sky') == 55
    assert score('colin') == 53
    assert score('') == 0


def test_score_uppercase():
    assert score('SKY') == 55


def test_score_mixed_case():
    assert score('Colin') == score('COLIN') == 53


@pytest.mark.parametrize('value', [None, 53, ['a', 'b']])
def test_score_not_a_string(value):
    with pytest.raises(InvalidArgumentError):
        score(value)
