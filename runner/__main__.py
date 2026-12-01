"""Run Project Euler solution files, each in its own process, with time and memory limits.

python -m runner 1 76                  # by problem ID
python -m runner --range 1-100         # inclusive range
python -m runner --folder PE_0100s     # one hundreds folder
python -m runner --all --snapshot      # everything from a frozen copy, saved as
                                       # private/snapshots/v<version>.csv
python -m runner diff 0.1.0 0.2.0      # compare two snapshots
"""

import argparse
import shutil
import signal
import sys
import tempfile
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from runner.execute import (
    GB,
    ROOT,
    Limits,
    RunResult,
    Progress,
    find_solutions,
    freeze,
    kill_active,
    run_file,
    running,
)
from runner.snapshot import RUNS, diff, project_version, snapshot_path, write_csv
from tools.table import Table

DISPLAY_WIDTH = 50


def select(args: argparse.Namespace) -> list[int]:
    available = find_solutions()
    if args.all:
        return sorted(available)
    wanted = set(args.ids)
    if args.range:
        low, high = map(int, args.range.split('-'))
        wanted |= set(range(low, high + 1))
    if args.folder:
        wanted |= {k for k, path in available.items() if path.parent.name == args.folder}
    missing = sorted(wanted - available.keys())
    if missing and not (args.range or args.folder):
        print(f'No solution file for: {", ".join(map(str, missing))}', file=sys.stderr)
    return sorted(wanted & available.keys())


def clip(value: object) -> str:
    text = str(value)
    return text if len(text) <= DISPLAY_WIDTH else text[: DISPLAY_WIDTH - 3] + '...'


def table_value(result: RunResult, column: str) -> str:
    # Verified answers show a Y, so they stand out; everything else is clipped to fit
    if column == 'verified':
        return 'Y' if result.verified else ''
    return clip(getattr(result, column))


def format_memory(rss: int) -> str:
    return f'{rss / GB:.1f} GB' if rss >= GB else f'{rss // 2**20} MB'


def progress_text(done: int, total: int, files: list[Progress], now: float, width: int) -> str:
    # e.g. "[12/348] 58 63s 4.1 GB | 70 12s 350 MB", oldest first, cut to the terminal width
    parts = [
        f'{p.problem} {now - p.start:.0f}s {format_memory(p.rss)}'
        for p in sorted(files, key=lambda p: p.start)
    ]
    line = f'[{done}/{total}] ' + ' | '.join(parts)
    return line if len(line) <= width else line[: width - 3] + '...'


class ProgressLine:
    """Keeps one line at the bottom of the terminal showing the files running right now."""

    INTERVAL = 0.5

    def __init__(self, total: int) -> None:
        self.total = total
        self.done = 0
        self.enabled = sys.stdout.isatty()
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        if self.enabled:
            self._thread.start()

    def _clear(self) -> None:
        sys.stdout.write('\r\033[K')

    def _draw(self) -> None:
        width = shutil.get_terminal_size().columns - 1
        text = progress_text(self.done, self.total, list(running.values()), time.monotonic(), width)
        self._clear()
        sys.stdout.write(text)
        sys.stdout.flush()

    def _loop(self) -> None:
        while not self._stop.wait(self.INTERVAL):
            with self._lock:
                self._draw()

    def print(self, message: str) -> None:
        # Print a finished file above the progress line, then redraw it
        with self._lock:
            if self.enabled:
                self._clear()
            print(message, flush=True)
            if self.enabled:
                self._draw()

    def close(self) -> None:
        if not self.enabled:
            return
        self._stop.set()
        self._thread.join()
        with self._lock:
            self._clear()
            sys.stdout.flush()


def run_all(
    problems: list[int],
    paths: dict[int, Path],
    limits: Limits,
    root: Path,
    jobs: int,
) -> list[RunResult]:
    results: list[RunResult] = []
    pool = ThreadPoolExecutor(max_workers=jobs)
    progress = ProgressLine(len(problems))
    try:
        futures = {pool.submit(run_file, k, paths[k], limits, root): k for k in problems}
        for done, future in enumerate(as_completed(futures), 1):
            file_results = future.result()
            results.extend(file_results)
            statuses = ', '.join(r.status for r in file_results)
            progress.done = done
            progress.print(f'[{done}/{len(problems)}] {futures[future]:>4}: {statuses}')
    except BaseException:
        # Solutions run in their own process groups, so they would outlive the runner
        pool.shutdown(wait=False, cancel_futures=True)
        kill_active()
        raise
    finally:
        progress.close()
        pool.shutdown()
    return results


def run(args: argparse.Namespace) -> int:
    snapshot = None
    if args.snapshot:
        snapshot = snapshot_path(project_version())
        if snapshot.exists() and not args.force:
            print(
                f'{snapshot.name} already exists; bump the version or pass --force', file=sys.stderr
            )
            return 1

    problems = select(args)
    if not problems:
        print('Nothing to run', file=sys.stderr)
        return 1
    limits = Limits(timeout=args.timeout, mem_bytes=int(args.mem * GB))

    with tempfile.TemporaryDirectory(prefix='euler-run-') as tmp:
        root = freeze(Path(tmp)) if args.snapshot or args.freeze else ROOT
        results = run_all(problems, find_solutions(root), limits, root, args.jobs)

    results.sort(key=lambda r: (r.problem, r.run))
    columns = ['problem', 'run', 'status', 'answer', 'verified', 'time', 'peak_mb', 'detail']
    rows = [[table_value(r, c) for c in columns] for r in results]
    print(Table(columns, rows))
    print(', '.join(f'{s}: {n}' for s, n in Counter(r.status for r in results).most_common()))

    path = snapshot or RUNS / f'{datetime.now():%Y-%m-%d_%H%M%S}.csv'
    write_csv(path, results)
    print(f'Saved to {path}')
    return 0


def run_diff(args: argparse.Namespace) -> int:
    changes = diff(snapshot_path(args.old), snapshot_path(args.new))
    if not changes:
        print('No differences')
        return 0
    print(Table(['file', 'run', 'change', 'old', 'new'], changes))
    return 0


def add_selection_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument('ids', nargs='*', type=int, help='problem IDs')
    parser.add_argument('--range', help='inclusive ID range, e.g. 1-100')
    parser.add_argument('--folder', help='hundreds folder, e.g. PE_0100s')
    parser.add_argument('--all', action='store_true')


def add_limit_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument('--jobs', type=int, default=1, help='files run in parallel (default 1)')
    parser.add_argument(
        '--timeout', type=float, default=120, help='seconds per Solution.run() (default 120)'
    )
    parser.add_argument('--mem', type=float, default=10, help='GB per file (default 10)')


def add_diff_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument('old', help='snapshot version, e.g. 0.1.0')
    parser.add_argument('new')


def check_selection(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if not (args.ids or args.range or args.folder or args.all):
        parser.error('give problem IDs, --range, --folder or --all')


def start(args: argparse.Namespace) -> int:
    # Turn a plain kill into an exception, so running solutions get cleaned up too
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(128 + signal.SIGTERM))
    return run(args)


def main() -> int:
    if sys.argv[1:2] == ['diff']:
        parser = argparse.ArgumentParser(prog='python -m runner diff')
        add_diff_arguments(parser)
        return run_diff(parser.parse_args(sys.argv[2:]))

    parser = argparse.ArgumentParser(
        prog='python -m runner', description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    add_selection_arguments(parser)
    add_limit_arguments(parser)
    parser.add_argument(
        '--snapshot', action='store_true', help='save as the current version (implies --freeze)'
    )
    parser.add_argument('--force', action='store_true', help='overwrite an existing snapshot')
    parser.add_argument(
        '--freeze', action='store_true', help='run from a copy, so edits made meanwhile are ignored'
    )
    args = parser.parse_args()
    check_selection(parser, args)
    return start(args)


if __name__ == '__main__':
    sys.exit(main())
