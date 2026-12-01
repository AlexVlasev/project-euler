import sys
import os
from csv import DictReader

from eulerlib.utils import pad_left

TEMPLATE = '''from eulerlib.solution import Solution


def solve():
    pass


solution = Solution(solve)
solution.run()
'''


def get_problem_data():
    fields = ['id', 'difficulty', 'title', 'date', 'timestamp']
    problems = dict()
    with open('private/account_info/all_problems.csv', 'r') as infile:
        reader = DictReader(infile, fields, delimiter=';')
        for datum in reader:
            if datum['id'] == 'id':
                continue
            problems[int(datum['id'])] = datum
    return problems

def get_header(problem_id, title, solved=False):
    padded = pad_left(problem_id, 4, '0')
    lines = [
        f'# PE {padded}: {title}',
        f'# https://projecteuler.net/problem={problem_id}',
        '',
        '',
    ]
    if solved:
        lines.insert(2, '# SOLVED')
    return '\n'.join(lines)

args = sys.argv
if len(args) == 1:
    print('No arguments supplied. Exiting...')
    sys.exit(0)

if args[1] == 'r':
    start = int(args[2])
    end = int(args[3])
    numbers = list(range(start, end + 1))
else:
    numbers = list(map(int, args[1:]))

problems = get_problem_data()

for number in numbers:
    bracket = (number // 100) * 100
    bracket = pad_left(bracket, 4, '0')
    folder = f'PE_{bracket}s'
    folder_path = os.path.join('solutions', folder)
    if not os.path.exists(folder_path):
        os.mkdir(folder_path)

    filename = 'PE_' + pad_left(number, 4, '0') + '.py'
    path = os.path.join(folder_path, filename)
    if os.path.exists(path):
        print(f'Path "{path}" exists. Skipping...')
        continue

    problem_data = problems.get(number, dict())
    if not problem_data:
        print(f'No data found for problem {number}')

    title = problem_data.get('title', '')
    lines = get_header(number, title)
    with open(path, 'w+') as outfile:
        outfile.write(lines + TEMPLATE)
