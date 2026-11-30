import os
import sys

from table import Table


def pad_left(string, length, character):
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'


def solved_problem(filepath: str) -> int:
    with open(filepath, 'r') as infile:
        for line in infile:
            if line.startswith('# SOLVED'):
                return 1
    return 0


folder = 'solutions'
batch_data = dict()
attempted = 0
solved = 0

all_problems = dict()
solved_problems = dict()
unsolved_problems = dict()

for sub_folder in sorted(os.listdir(folder)):
    if not sub_folder.startswith('PE_'):
        continue
    level = sub_folder.split('_')[1][:-1]
    batch_data[level] = [0, 0]
    sub_folder_path = os.path.join(folder, sub_folder)
    for filename in sorted(os.listdir(sub_folder_path)):
        if not filename.startswith('PE_'):
            continue
        filepath = os.path.join(sub_folder_path, filename)

        problem_id = filename.split('_')[1].split('.')[0]
        data = [problem_id, filepath]

        if level not in all_problems:
            all_problems[level] = []
        all_problems[level].append(data)

        is_solved = solved_problem(filepath)
        attempted += 1
        solved += is_solved

        batch_data[level][0] += 1
        batch_data[level][1] += is_solved

        if is_solved == 0:
            if level not in unsolved_problems:
                unsolved_problems[level] = []
            unsolved_problems[level].append(data)
        else:
            if level not in solved_problems:
                solved_problems[level] = []
            solved_problems[level].append(data)

header = ['Level', 'Attempted', 'Solved', 'Solved']
rows = []
for level, (att, sol) in batch_data.items():
    percent_solved = int(100 * sol / att) if att > 0 else 0
    row = [level, att, sol, str(percent_solved) + ' %']
    rows.append(row)

table = Table(header, rows)
print(table)
print()

attempted_pad = pad_left(attempted, 4, ' ')
solved_pad = pad_left(solved, 4, ' ')
percent = str(int(100 * solved / attempted))
percent_pad = pad_left(percent, 4, ' ') + ' %'
print(f'Attempted : {attempted_pad}')
print(f'Solved    : {solved_pad}')
print(f'Solved %  : {percent_pad}')

if len(sys.argv) != 2:
    exit()

arg = sys.argv[1]
allowed = ['-s', '-u', '-a']
if arg not in allowed:
    print(f'Argument "{arg}" not one of: {allowed}')
    exit(1)

iterable = dict()
header = ''
match arg:
    case '-s':
        iterable = solved_problems
        header = 'Solved Problems'
    case '-u':
        iterable = unsolved_problems
        header = 'Unsolved Problems'
    case '-a':
        iterable = all_problems
        header = 'All Problems'
    case _:
        raise Exception('Code should not go here')


width = 34
separator = '\n' + '-' * width

print(separator)
print(f'\n{header}')
print(separator)

for level, problems in iterable.items():
    print(f'\nLevel {level}\n')
    for problem_id, filepath in problems:
        pad_id = pad_left(problem_id, 4, '0')
        print(pad_id, filepath)
    print(separator)

missing = [
    19, 54, 59, 61, 68, 72, 80, 86, 89, 95, 
    100, 101, 121, 126, 132, 134, 135, 136, 137, 138, 140, 144, 146, 178, 179, 183, 188, 197,
    205, 216, 235, 250, 271, 277,
    304, 307, 317, 332, 346, 356, 380,
    407, 410, 429, 449, 457, 487, 498,
    501, 516, 590,
    607, 613, 694,
    751,
    836,
]
