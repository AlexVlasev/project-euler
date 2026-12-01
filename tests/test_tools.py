from pathlib import Path

import pytest

import cli
from tools import lines, new, stats
from tools.paths import solution_path

CSV = 'id;difficuly;title;date;timestamp\n97;5;Large Non-Mersenne Prime;2004-12-17;0\n'


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.mark.parametrize(
    'problem_id, expected',
    [(1, 'PE_0000s/PE_0001.py'), (97, 'PE_0000s/PE_0097.py'), (1000, 'PE_1000s/PE_1000.py')],
)
def test_solution_path(problem_id, expected):
    assert solution_path(problem_id, Path('s')) == Path('s') / expected


def test_get_header():
    assert (
        new.get_header(97, 'Title') == '# PE 0097: Title\n# https://projecteuler.net/problem=97\n\n'
    )
    assert new.get_header(97, 'Title', solved=True).splitlines()[2] == '# SOLVED'


def test_create(tmp_path, capsys):
    csv = write(tmp_path / 'problems.csv', CSV)
    created = new.create([97, 5], tmp_path / 'solutions', csv)
    assert created == [
        solution_path(97, tmp_path / 'solutions'),
        solution_path(5, tmp_path / 'solutions'),
    ]
    text = created[0].read_text()
    assert text.startswith('# PE 0097: Large Non-Mersenne Prime\n')
    assert '# SOLVED' not in text
    compile(text, 'PE_0097.py', 'exec')
    assert 'No data found for problem 5' in capsys.readouterr().out
    assert created[1].read_text().startswith('# PE 0005: \n')

    # Existing files are never overwritten
    created[0].write_text('mine')
    assert new.create([97], tmp_path / 'solutions', csv) == []
    assert created[0].read_text() == 'mine'


@pytest.fixture
def solutions(tmp_path):
    root = tmp_path / 'solutions'
    write(root / 'PE_0000s' / 'PE_0001.py', '# PE 0001: A\n# url\n# SOLVED\n')
    write(root / 'PE_0000s' / 'PE_0002.py', '# PE 0002: B\n# url\n')
    write(root / 'PE_0100s' / 'PE_0101.py', '# PE 0101: C\n# url\n# SOLVED\n')
    write(root / 'PE_0100s' / 'notes.txt', '# SOLVED\n')
    write(root / 'PE_0200s' / 'PE_0201.txt', '# SOLVED\n')
    write(root / 'other' / 'PE_0301.py', '# SOLVED\n')
    return root


def test_stats_collect(solutions):
    result = stats.collect(solutions)
    assert result.levels == {'0000': [2, 1], '0100': [1, 1], '0200': [0, 0]}
    assert (result.attempted, result.solved) == (3, 2)
    assert [p for p, _ in result.problems['solved']['0000']] == ['0001']
    assert [p for p, _ in result.problems['unsolved']['0000']] == ['0002']
    assert [p for level in result.problems['all'].values() for p, _ in level] == [
        '0001',
        '0002',
        '0101',
    ]


def test_stats_output(solutions):
    result = stats.collect(solutions)
    text = stats.summary(result)
    assert '|  0000 |         2 |      1 |   50 % |' in text
    assert text.endswith('Attempted :    3\nSolved    :    2\nSolved %  :   66 %')
    listing = stats.listing(result, 'unsolved')
    assert 'Unsolved Problems' in listing
    assert '0002 ' in listing and '0001 ' not in listing


def test_stats_empty(tmp_path):
    (tmp_path / 'solutions').mkdir()
    assert 'Solved %  :    0 %' in stats.summary(stats.collect(tmp_path / 'solutions'))


def test_count_lines():
    source = ['import os\n', '\n', '# comment\n', '"""Doc"""\n', '    # ===\n', 'x = 1  # note\n']
    assert lines.count_lines(source) == 2


def test_lines(tmp_path, capsys):
    write(tmp_path / 'a.py', 'x = 1\ny = 2\n')
    write(tmp_path / 'pkg' / 'b.py', '# only a comment\n')
    write(tmp_path / 'tests' / 'test_a.py', 'def test():\n    pass\n')
    write(tmp_path / 'notes.txt', 'not python\n')
    tree, totals = lines.collect(tmp_path)
    assert tree == {'a.py': 2, 'tests': {'test_a.py': 2}}
    assert totals == {'code': [2, 2], 'test': [2, 1]}

    log = tmp_path / 'lines.log'
    lines.main(tmp_path, log)
    assert 'Code lines: 2 in 2 files' in capsys.readouterr().out
    assert log.read_text().endswith(' :: 2 :: 2 :: 2 :: 1\n')
    lines.main(tmp_path, None)
    assert len(log.read_text().splitlines()) == 1


def test_parse_range():
    assert cli.parse_range('920-923') == [920, 921, 922, 923]
    with pytest.raises(Exception):
        cli.parse_range('9-x')


@pytest.mark.parametrize(
    'argv, expected',
    [(['stats'], None), (['stats', '--solved'], 'solved'), (['stats', '--all'], 'all')],
)
def test_cli_stats(monkeypatch, argv, expected):
    seen = []
    monkeypatch.setattr(stats, 'main', lambda name: seen.append(name) or 0)
    assert cli.main(argv) == 0
    assert seen == [expected]


def test_cli_new(monkeypatch):
    seen = []
    monkeypatch.setattr(new, 'main', lambda numbers: seen.append(numbers) or 0)
    assert cli.main(['new', '5', '920', '--range', '919-921']) == 0
    assert seen == [[5, 919, 920, 921]]


@pytest.mark.parametrize('argv', [[], ['new'], ['run'], ['stats', '--solved', '--unsolved']])
def test_cli_errors(argv):
    with pytest.raises(SystemExit) as error:
        cli.main(argv)
    assert error.value.code == 2
