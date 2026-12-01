"""Count code and test lines per file, print the tree and append the totals to the log."""

import json
import os
from datetime import datetime
from pathlib import Path

from tools.paths import LINES_LOG, ROOT

IGNORE = ['===', '"""', '#']
# Test code is everything under tests/, matching testpaths in pyproject.toml
TEST_DIR = 'tests'


def count_lines(lines: list[str]) -> int:
    # Non-blank lines that aren't comments, docstring delimiters or banners
    count = 0
    for line in lines:
        stripped = line.strip()
        if stripped and not any(stripped.startswith(prefix) for prefix in IGNORE):
            count += 1
    return count


def add_to_dict_path(dictionary: dict, keys: list[str], value: int) -> None:
    current_level = dictionary
    for key in keys[:-1]:
        current_level = current_level.setdefault(key, {})
    current_level[keys[-1]] = value


def is_test_file(parts: list[str]) -> bool:
    return parts[0] == TEST_DIR


def log(message: str, log_path: Path = LINES_LOG) -> None:
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with log_path.open('a+') as outfile:
        outfile.write(f'{timestamp} :: {message}\n')


def collect(root: Path = ROOT) -> tuple[dict, dict[str, list[int]]]:
    # Returns the per-file tree and [lines, files] totals for 'code' and 'test'
    tree: dict = {}
    totals = {'code': [0, 0], 'test': [0, 0]}
    for path, _, files in sorted(os.walk(root)):
        for file in files:
            if not file.endswith('.py'):
                continue
            filepath = os.path.join(path, file)
            with open(filepath, 'r') as infile:
                file_lines = count_lines(infile.readlines())

            parts = os.path.relpath(filepath, root).split(os.sep)
            kind = 'test' if is_test_file(parts) else 'code'
            totals[kind][0] += file_lines
            totals[kind][1] += 1

            if file_lines > 0:
                add_to_dict_path(tree, parts, file_lines)
    return tree, totals


def main(root: Path = ROOT, log_path: Path | None = LINES_LOG) -> int:
    tree, totals = collect(root)
    printout = json.dumps(tree, indent=2).replace('"', '').replace('.py', '')
    print(printout)
    (code_lines, code_files), (test_lines, test_files) = totals['code'], totals['test']
    print(f'\nCode lines: {code_lines:,} in {code_files} files')
    print(f'Test lines: {test_lines:,} in {test_files} files')
    if log_path is not None:
        log(f'{code_lines} :: {code_files} :: {test_lines} :: {test_files}', log_path)
    return 0
