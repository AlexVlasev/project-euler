from pathlib import Path

# Everything is relative to the repo root, so the tools work from any directory
ROOT = Path(__file__).resolve().parent.parent
SOLUTIONS = ROOT / 'solutions'
TESTS = ROOT / 'tests'
LINES_LOG = ROOT / 'private' / 'logs' / 'lines.log'
PROBLEM_DATA = ROOT / 'private' / 'account_info' / 'all_problems.csv'


def solution_path(problem_id: int, solutions: Path = SOLUTIONS) -> Path:
    # e.g. 97 -> solutions/PE_0000s/PE_0097.py
    return solutions / f'PE_{problem_id // 100 * 100:04d}s' / f'PE_{problem_id:04d}.py'
