import os
import csv

print('File already ran. Exiting...')
exit()

def pad_left(string, length, character):
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'

def fill_solve(filepath: str, problem_data: dict) -> None:
    lines = []
    with open(filepath, 'r') as infile:
        for line in infile:
            lines.append(line.rstrip())
    
    added = False
    if lines[0].endswith(':'):
        added = True
        lines[0] += ' ' + problem_data['title']

    if not lines[2].startswith('# SOLVED'):
        lines.insert(2, '# SOLVED')
        added = True
    lines = list(map(lambda l: l + '\n', lines))

    if added:
        with open(filepath, 'w') as outfile:
            outfile.writelines(lines)
        print(filepath, problem_data['title'])

problem_data = dict()
with open('private/data_2025.csv') as infile:
    reader = csv.DictReader(infile, ['id', 'difficulty', 'title'], delimiter=';')
    for dict_row in reader:
        if dict_row['id'] == 'id':
            continue
        problem_data[int(dict_row['id'])] = dict_row


folder = 'solutions'
batch_data = dict()
attempted = 0
solved = 0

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
        problem_id = int(filename.split('_')[1].split('.')[0])
        if problem_id not in problem_data:
            continue
        
        # print(problem_id, problem_data[problem_id]['title'])
        fill_solve(filepath, problem_data[problem_id])
