"""Attempted and solved counts per hundreds folder, from the `# SOLVED` header line."""

from dataclasses import dataclass, field
from pathlib import Path

from eulerlib.utils import pad_left
from tools.paths import ROOT, SOLUTIONS
from tools.table import Table

LISTS = {'solved': 'Solved Problems', 'unsolved': 'Unsolved Problems', 'all': 'All Problems'}


def is_solved(path: Path) -> bool:
    with path.open() as infile:
        return any(line.startswith('# SOLVED') for line in infile)


@dataclass
class Stats:
    # Per level (e.g. '0100'): [attempted, solved], and (id, path) pairs per list
    levels: dict[str, list[int]] = field(default_factory=dict)
    problems: dict[str, dict[str, list[tuple[str, str]]]] = field(
        default_factory=lambda: {name: {} for name in LISTS}
    )

    @property
    def attempted(self) -> int:
        return sum(att for att, _ in self.levels.values())

    @property
    def solved(self) -> int:
        return sum(sol for _, sol in self.levels.values())


def collect(solutions: Path = SOLUTIONS) -> Stats:
    stats = Stats()
    for folder in sorted(solutions.iterdir()):
        if not (folder.is_dir() and folder.name.startswith('PE_')):
            continue
        level = folder.name.split('_')[1][:-1]
        stats.levels[level] = [0, 0]
        for path in sorted(folder.glob('PE_*.py')):
            problem_id = path.stem.split('_')[1]
            try:
                shown = str(path.relative_to(ROOT))
            except ValueError:
                shown = str(path)
            entry = (problem_id, shown)
            solved = is_solved(path)
            stats.levels[level][0] += 1
            stats.levels[level][1] += solved
            for name in ('all', 'solved' if solved else 'unsolved'):
                stats.problems[name].setdefault(level, []).append(entry)
    return stats


def summary(stats: Stats) -> str:
    rows = []
    for level, (att, sol) in stats.levels.items():
        percent = int(100 * sol / att) if att else 0
        rows.append([level, att, sol, f'{percent} %'])
    table = Table(['Level', 'Attempted', 'Solved', 'Solved'], rows)
    percent = str(int(100 * stats.solved / stats.attempted)) if stats.attempted else '0'
    return '\n'.join(
        [
            str(table),
            '',
            f'Attempted : {pad_left(stats.attempted, 4, " ")}',
            f'Solved    : {pad_left(stats.solved, 4, " ")}',
            f'Solved %  : {pad_left(percent, 4, " ")} %',
        ]
    )


def listing(stats: Stats, name: str) -> str:
    separator = '\n' + '-' * 34
    lines = [separator, f'\n{LISTS[name]}', separator]
    for level, problems in stats.problems[name].items():
        lines.append(f'\nLevel {level}\n')
        for problem_id, path in problems:
            lines.append(f'{pad_left(problem_id, 4, "0")} {path}')
        lines.append(separator)
    return '\n'.join(lines)


def main(list_name: str | None = None, solutions: Path = SOLUTIONS) -> int:
    stats = collect(solutions)
    print(summary(stats))
    if list_name:
        print(listing(stats, list_name))
    return 0
