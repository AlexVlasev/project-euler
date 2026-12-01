import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import TextIO

import psutil

from eulerlib.solution import RUNNER_ENV, RUNNER_PREFIX, RUNNER_TIMEOUT_ENV

ROOT = Path(__file__).resolve().parent.parent
# Everything a solution file needs at run time, relative to the root it runs from
RUNTIME_DIRS = ['eulerlib', 'solutions', 'data']
POLL_SECONDS = 0.5
GB = 1024**3

# Process groups still running, so they can be killed if the runner itself is stopped
_active: set[subprocess.Popen] = set()


@dataclass
class RunResult:
    problem: int
    file: str
    run: int
    status: str  # ok | error | crash | timeout | memory | no-solution
    answer: str = ''
    answer_hash: str = ''  # of the full answer, so changes past the CSV truncation still show
    time: float = 0.0  # solve time reported by Solution, or wall time for abnormal exits
    wall: float = 0.0  # wall time of the whole file
    peak_mb: int = 0
    verified: bool = False
    detail: str = ''

    @classmethod
    def columns(cls) -> list[str]:
        return [f.name for f in fields(cls)]

    def row(self) -> list[object]:
        return [getattr(self, name) for name in self.columns()]


@dataclass
class Limits:
    timeout: float = 60.0  # per Solution.run(), enforced inside the solution process
    mem_bytes: int = 10 * GB  # per file
    # Extra time before the runner kills a file making no progress, e.g. stuck in a C call
    grace: float = 10.0

    @property
    def stall(self) -> float:
        return self.timeout + self.grace


@dataclass
class _Watch:
    peak: int = 0
    reason: str = ''  # timeout | memory, when the watchdog killed the process
    pids: set[int] = field(default_factory=set)


@dataclass
class Progress:
    problem: int
    start: float = field(default_factory=time.monotonic)
    rss: int = 0  # current memory of the file's process tree, updated by the watchdog


# Files running right now, by problem, for the live progress line
running: dict[int, Progress] = {}


def find_solutions(root: Path = ROOT) -> dict[int, Path]:
    pattern = 'solutions/PE_*s/PE_*.py'
    return {int(path.stem.split('_')[1]): path for path in sorted(root.glob(pattern))}


def freeze(destination: Path) -> Path:
    """Copy the run-time files, so edits made during a long run don't leak into it."""
    ignore = shutil.ignore_patterns('.git', '__pycache__', '.DS_Store')
    for name in RUNTIME_DIRS:
        shutil.copytree(ROOT / name, destination / name, ignore=ignore)
    return destination


def kill_active() -> None:
    for popen in list(_active):
        _kill_group(popen)


def _tree_rss(proc: psutil.Process) -> int:
    total = 0
    for p in [proc, *proc.children(recursive=True)]:
        try:
            total += p.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return total


def _kill_group(popen: subprocess.Popen) -> None:
    try:
        os.killpg(popen.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        # Already gone; macOS raises PermissionError while the exited process isn't reaped yet
        pass


def _watch(
    popen: subprocess.Popen, limits: Limits, output: TextIO, progress: Progress | None = None
) -> _Watch:
    """Kill the process above the memory limit, or when no run starts or ends for too long."""
    watch = _Watch()
    last_progress = time.monotonic()
    tail = ''  # end of the previous read, in case a runner line was split across reads
    proc = psutil.Process(popen.pid)
    while popen.poll() is None:
        try:
            rss = _tree_rss(proc)
        except psutil.NoSuchProcess:
            break
        watch.peak = max(watch.peak, rss)
        if progress:
            progress.rss = rss
        chunk = tail + output.read()
        if RUNNER_PREFIX in chunk:
            last_progress = time.monotonic()
        tail = chunk[-len(RUNNER_PREFIX) :]
        if watch.peak > limits.mem_bytes:
            watch.reason = 'memory'
        elif time.monotonic() - last_progress > limits.stall:
            watch.reason = 'timeout'
        if watch.reason:
            _kill_group(popen)
            break
        time.sleep(POLL_SECONDS)
    popen.wait()
    return watch


def _last_line(text: str) -> str:
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return lines[-1].strip()[:200] if lines else ''


def run_file(problem: int, path: Path, limits: Limits, root: Path = ROOT) -> list[RunResult]:
    env = {
        **os.environ,
        RUNNER_ENV: '1',
        RUNNER_TIMEOUT_ENV: str(limits.timeout),
        'PYTHONPATH': str(root),
        'PYTHONUNBUFFERED': '1',
    }
    rel = str(path.relative_to(root))
    # Temp files instead of pipes so chatty solutions can't block on a full pipe buffer.
    # The watchdog reads stdout through its own handle, so it doesn't move the child's offset.
    with (
        tempfile.NamedTemporaryFile('w+') as out,
        tempfile.TemporaryFile('w+') as err,
        open(out.name) as progress,
    ):
        start = time.monotonic()
        popen = subprocess.Popen(
            [sys.executable, str(path)],
            cwd=root,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            start_new_session=True,  # own process group, so the whole tree can be killed
        )
        _active.add(popen)
        running[problem] = Progress(problem, start)
        try:
            watch = _watch(popen, limits, progress, running[problem])
        finally:
            _active.discard(popen)
            running.pop(problem, None)
        wall = time.monotonic() - start
        out.seek(0)
        err.seek(0)
        stdout, stderr = out.read(), err.read()

    peak_mb = watch.peak // 2**20
    results = []
    plain_lines = []
    for line in stdout.splitlines():
        if line.startswith(RUNNER_PREFIX):
            data = json.loads(line[len(RUNNER_PREFIX) :])
            if data.get('event') == 'start':
                continue
            results.append(
                RunResult(
                    problem,
                    rel,
                    len(results) + 1,
                    data['status'],
                    answer=data.get('answer', ''),
                    time=round(data['time'], 3),
                    verified=data.get('verified', False),
                    detail=data.get('detail', ''),
                )
            )
        else:
            plain_lines.append(line)

    code = popen.returncode
    abnormal = None
    if watch.reason == 'timeout':
        abnormal = RunResult(
            problem, rel, 0, 'timeout', detail=f'killed after {limits.stall:g}s without progress'
        )
    elif watch.reason == 'memory':
        abnormal = RunResult(problem, rel, 0, 'memory', detail=f'killed above {peak_mb:,} MB')
    elif code < 0:
        abnormal = RunResult(problem, rel, 0, 'crash', detail=signal.Signals(-code).name)
    elif code != 0:
        abnormal = RunResult(problem, rel, 0, 'error', detail=_last_line(stderr))
    elif not results:
        # Files not yet using Solution: keep their last printed line for reference
        abnormal = RunResult(
            problem, rel, 0, 'no-solution', detail=_last_line('\n'.join(plain_lines))
        )

    if abnormal:
        abnormal.run = len(results) + 1
        abnormal.time = round(wall, 3)
        results.append(abnormal)
    for result in results:
        result.wall = round(wall, 3)
        result.peak_mb = peak_mb
        if result.answer:
            result.answer_hash = hashlib.sha1(result.answer.encode()).hexdigest()[:12]
    return results
