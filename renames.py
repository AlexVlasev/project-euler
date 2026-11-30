import os


def pad_left(string, length, character):
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'


for filename in sorted(os.listdir('solutions')):
    if not filename.endswith('.py'):
        continue
    if '_' in filename:
        continue
    problem_id = pad_left(filename[2:5], 4, '0')
    filename_new = f'PE_{problem_id}.py'
    source = os.path.join('solutions', filename)
    destination = os.path.join('solutions', filename_new)
    os.rename(source, destination)
    print(source, '-->', destination)
