import os
import json
import datetime


def json_printout(string, indent=4):
    return json.dumps(string, indent=indent)


def add_to_dict_path(dictionary, keys, value):
    current_level = dictionary
    for key in keys[:-1]:
        if key not in current_level:
            current_level[key] = dict()
        current_level = current_level[key]

    current_level[keys[-1]] = value


IGNORE = ['===', '"""', '#']
LOG_PATH = 'private/logs/lines.log'
TEST_DIR = 'tests'


def log(log_string):
    dt = datetime.datetime.now()
    date = str(dt.date())
    time = str(dt.time()).split('.')[0]
    timestamp = f'{date} {time}'
    log = f'{timestamp} :: {log_string}\n'

    with open(LOG_PATH, 'a+') as outfile:
        outfile.writelines([log])


def count_lines(lines):
    count = 0
    for line in lines:
        _line: str = line.strip()
        if not _line:
            continue
        to_continue = False
        for prefix in IGNORE:
            if _line.startswith(prefix):
                to_continue = True
                break
        if to_continue:
            continue
        count += 1
    return count


def is_test_file(parts):
    # Test code is everything under tests/, matching testpaths in pyproject.toml
    return parts[0] == TEST_DIR


def get_code_lines():
    tree = dict()
    code_lines = 0
    code_files = 0
    test_lines = 0
    test_files = 0
    for path, _, files in sorted(os.walk('.')):
        for file in files:
            if not file.endswith('.py'):
                continue
            filepath = os.path.join(path, file)
            with open(filepath, 'r') as infile:
                file_lines = count_lines(infile.readlines())

            parts = os.path.relpath(filepath, '.').split(os.sep)
            if is_test_file(parts):
                test_lines += file_lines
                test_files += 1
            else:
                code_lines += file_lines
                code_files += 1

            if file_lines > 0:
                add_to_dict_path(tree, parts, file_lines)

    printout = json_printout(tree, indent=2)
    printout = printout.replace('"', '')
    printout = printout.replace('.py', '')
    print(printout)
    print(f'\nCode lines: {code_lines:,} in {code_files} files')
    print(f'Test lines: {test_lines:,} in {test_files} files')
    log(f'{code_lines} :: {code_files} :: {test_lines} :: {test_files}')


if __name__ == '__main__':
    get_code_lines()
