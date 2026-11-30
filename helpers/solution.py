import time
import sys
from typing import Callable

from helpers.utils import two_decimals


class Solution:
    def __init__(self, solve: Callable, debug: bool = False) -> None:
        caller = sys._getframe(1)
        filename = caller.f_code.co_filename
        self.problem_id = int(filename.split('/')[-1].split('_')[1].split('.')[0])
        self.solve = solve
        self.debug = debug

    def run(self, verified: bool = False) -> object:
        start = time.time()
        try:
            answer = self.solve()
        except Exception as e:
            print(f'Failed to run solution for : {self.problem_id}')
            if self.debug:
                raise e
            return 0
        end = time.time()

        timing = end - start
        self.print_stats(answer, timing, verified=verified)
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
