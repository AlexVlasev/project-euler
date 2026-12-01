import json
import os
import signal
import time
import sys
from typing import Callable

from eulerlib.utils import two_decimals

# Set by the runner (see runner/execute.py); each run then also emits machine-readable lines
RUNNER_ENV = 'EULER_RUNNER'
RUNNER_PREFIX = '@@EULER '
# Seconds each run may take when started by the runner
RUNNER_TIMEOUT_ENV = 'EULER_TIMEOUT'


class RunTimeout(BaseException):
    # BaseException, so `except Exception` blocks inside solutions can't swallow it
    pass


def report_to_runner(**fields: object) -> None:
    if os.environ.get(RUNNER_ENV):
        print(RUNNER_PREFIX + json.dumps(fields, default=str), flush=True)


def _raise_timeout(signum, frame):
    raise RunTimeout()


def _set_timer(seconds: float) -> None:
    # Only interrupts Python code; the runner kills the process if a C call runs past it
    signal.signal(signal.SIGALRM, _raise_timeout)
    signal.setitimer(signal.ITIMER_REAL, seconds)


class Solution:
    def __init__(self, solve: Callable, debug: bool = False) -> None:
        caller = sys._getframe(1)
        filename = caller.f_code.co_filename
        self.problem_id = int(filename.split('/')[-1].split('_')[1].split('.')[0])
        self.solve = solve
        self.debug = debug

    def run(self, verified: bool = False) -> object:
        report_to_runner(event='start')
        timeout = float(os.environ.get(RUNNER_TIMEOUT_ENV, 0))
        start = time.time()
        try:
            if timeout:
                _set_timer(timeout)
            answer = self.solve()
        except RunTimeout:
            print(f'Timed out after {timeout:g} s : {self.problem_id}')
            report_to_runner(
                status='timeout', time=time.time() - start, detail=f'stopped after {timeout:g}s'
            )
            return 0
        except Exception as e:
            print(f'Failed to run solution for : {self.problem_id}')
            report_to_runner(
                status='error', time=time.time() - start, detail=f'{type(e).__name__}: {e}'
            )
            if self.debug:
                raise e
            return 0
        finally:
            if timeout:
                signal.setitimer(signal.ITIMER_REAL, 0)
        end = time.time()

        timing = end - start
        self.print_stats(answer, timing, verified=verified)
        report_to_runner(status='ok', answer=str(answer), time=timing, verified=verified)
        return answer

    def print_stats(self, answer: object, timing: float, verified: bool = False):
        print()
        print(f'Problem : {self.problem_id}')
        string = f'Answer  : {answer}'
        print(string)
        try:
            string2 = f'Answer  : {int(answer):,}'  # type: ignore
            if string != string2:
                print(string2)
        except ValueError:
            pass
        except TypeError:
            pass
        time_string = two_decimals(timing)
        print(f'Timing  : {time_string} s')
        if verified:
            print('\nSolution is verified')
        else:
            print('\nSolution is not yet verified')
