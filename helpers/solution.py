import time
from typing import Callable

from helpers.utils import two_decimals


class Solution:
    def __init__(self, problem_id: int, solve: Callable, debug=False) -> None:
        self.problem_id = problem_id
        self.solve = solve
        self.debug = debug

    def run(self) -> object:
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
        self.print_stats(answer, timing)
        return answer

    def print_stats(self, answer: object, timing: float):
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
        time_string = two_decimals(timing)
        print(f'Timing  : {time_string} s')
