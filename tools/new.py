"""Create new solution files with the header and the Solution boilerplate."""

from csv import DictReader
from pathlib import Path

from tools.paths import PROBLEM_DATA, SOLUTIONS, solution_path

TEMPLATE = '''from eulerlib.solution import Solution


def solve():
    return ''


solution = Solution(solve)
solution.run()
'''


def get_problem_data(csv_path: Path = PROBLEM_DATA) -> dict[int, dict[str, str]]:
    fields = ['id', 'difficulty', 'title', 'date', 'timestamp']
    problems = {}
    with csv_path.open() as infile:
        for datum in DictReader(infile, fields, delimiter=';'):
            if datum['id'] == 'id':
                continue
            problems[int(datum['id'])] = datum
    return problems


def get_header(problem_id: int, title: str, solved: bool = False) -> str:
    lines = [
        f'# PE {problem_id:04d}: {title}',
        f'# https://projecteuler.net/problem={problem_id}',
        '',
        '',
    ]
    if solved:
        lines.insert(2, '# SOLVED')
    return '\n'.join(lines)


def create(
    numbers: list[int], solutions: Path = SOLUTIONS, csv_path: Path = PROBLEM_DATA
) -> list[Path]:
    problems = get_problem_data(csv_path)
    created = []
    for number in numbers:
        path = solution_path(number, solutions)
        if path.exists():
            print(f'Path "{path}" exists. Skipping...')
            continue
        path.parent.mkdir(parents=True, exist_ok=True)

        problem_data = problems.get(number, {})
        if not problem_data:
            print(f'No data found for problem {number}')
        path.write_text(get_header(number, problem_data.get('title', '')) + TEMPLATE)
        created.append(path)
        print(f'Created {path}')
    return created


def main(numbers: list[int]) -> int:
    create(numbers)
    return 0
