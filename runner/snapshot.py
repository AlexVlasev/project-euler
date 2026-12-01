import csv
import tomllib
from pathlib import Path

from runner.execute import ROOT, RunResult

SNAPSHOTS = ROOT / 'private' / 'snapshots'
RUNS = ROOT / 'private' / 'runs'
# A run counts as noticeably slower/faster when both changed by this factor and this many seconds
TIME_FACTOR = 2.0
TIME_MIN_DELTA = 1.0
# Long text fields (printouts returned as answers, error messages) are cut to this in the CSV
CSV_TEXT_WIDTH = 200
CSV_TEXT_FIELDS = {'answer', 'detail'}


def truncate(text: str, width: int = CSV_TEXT_WIDTH) -> str:
    return text if len(text) <= width else text[: width - 3] + '...'


def project_version() -> str:
    with open(ROOT / 'pyproject.toml', 'rb') as infile:
        return tomllib.load(infile)['project']['version']


def snapshot_path(version: str) -> Path:
    return SNAPSHOTS / f'v{version.removeprefix("v")}.csv'


def write_csv(path: Path, results: list[RunResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='') as outfile:
        # csv quotes fields with commas, quotes or newlines, so printouts can't break the columns
        writer = csv.writer(outfile)
        columns = RunResult.columns()
        writer.writerow(columns)
        for result in results:
            writer.writerow(
                truncate(str(value)) if name in CSV_TEXT_FIELDS else value
                for name, value in zip(columns, result.row())
            )


def read_csv(path: Path) -> dict[tuple[str, int], dict[str, str]]:
    with open(path, newline='') as infile:
        return {(row['file'], int(row['run'])): row for row in csv.DictReader(infile)}


def answers_differ(before: dict[str, str], after: dict[str, str]) -> bool:
    # The v0.1.0 baseline predates answer_hash, so fall back to the (possibly truncated) answers
    if 'answer_hash' in before and 'answer_hash' in after:
        return before['answer_hash'] != after['answer_hash']
    return truncate(before['answer']) != truncate(after['answer'])


def diff(old_path: Path, new_path: Path) -> list[list[object]]:
    """Rows of (file, run, change, old, new); answer changes are reported without the values."""
    old, new = read_csv(old_path), read_csv(new_path)
    changes = []
    for key in sorted(old.keys() | new.keys()):
        file, run = key
        if key not in new:
            changes.append([file, run, 'removed', old[key]['status'], ''])
            continue
        if key not in old:
            changes.append([file, run, 'added', '', new[key]['status']])
            continue
        before, after = old[key], new[key]
        if before['status'] != after['status']:
            changes.append([file, run, 'status', before['status'], after['status']])
        elif answers_differ(before, after):
            changes.append([file, run, 'answer', '', ''])
        t0, t1 = float(before['time']), float(after['time'])
        slow, fast = max(t0, t1), min(t0, t1)
        if slow - fast >= TIME_MIN_DELTA and slow >= TIME_FACTOR * fast:
            changes.append([file, run, 'time', f'{t0:.2f}s', f'{t1:.2f}s'])
    return changes
