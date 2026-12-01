from pathlib import Path

import pytest

from eulerlib.file import convert_file_to_matrix, file_lines, int_rows

DATA = Path(__file__).resolve().parent.parent / 'data'


def write(tmp_path: Path, text: str) -> str:
    path = tmp_path / 'data.txt'
    path.write_text(text)
    return str(path)


def test_file_lines_strips(tmp_path):
    path = write(tmp_path, '  abc \n\tdef\n\nghi')
    assert file_lines(path) == ['abc', 'def', '', 'ghi']


def test_file_lines_empty(tmp_path):
    assert file_lines(write(tmp_path, '')) == []


def test_int_rows(tmp_path):
    path = write(tmp_path, '3\n7 4\n2 4 6\n8 5 9 3\n')
    assert int_rows(path) == [[3], [7, 4], [2, 4, 6], [8, 5, 9, 3]]


def test_int_rows_leading_zeros(tmp_path):
    assert int_rows(write(tmp_path, '08 02\n')) == [[8, 2]]


def test_int_rows_repeated_whitespace(tmp_path):
    assert int_rows(write(tmp_path, '1  2\t3\n')) == [[1, 2, 3]]


def test_int_rows_blank_line(tmp_path):
    assert int_rows(write(tmp_path, '1\n\n2 3\n')) == [[1], [2, 3]]


def test_convert_file_to_matrix(tmp_path):
    path = write(tmp_path, '1,2,3\n4,5,6\n')
    assert convert_file_to_matrix(path) == [[1, 2, 3], [4, 5, 6]]


def test_convert_file_to_matrix_no_final_newline(tmp_path):
    assert convert_file_to_matrix(write(tmp_path, '1,2\n3,4')) == [[1, 2], [3, 4]]


def test_convert_file_to_matrix_space_delimiter(tmp_path):
    path = write(tmp_path, ' 7  53 183\n497 383  563 \n')
    assert convert_file_to_matrix(path, delimiter=' ') == [[7, 53, 183], [497, 383, 563]]


def test_convert_file_to_matrix_skips_blank_lines(tmp_path):
    assert convert_file_to_matrix(write(tmp_path, '1,2\n\n3,4\n\n')) == [[1, 2], [3, 4]]


@pytest.mark.parametrize('name', ['PE_0018', 'PE_0067'])
def test_int_rows_on_data(name):
    rows = int_rows(str(DATA / name))
    assert [len(row) for row in rows] == list(range(1, len(rows) + 1))
    expected = [list(map(int, line.split())) for line in (DATA / name).read_text().splitlines()]
    assert rows == expected


def test_int_rows_on_data_11():
    grid = int_rows(str(DATA / 'PE_0011'))
    assert len(grid) == 20
    assert all(len(row) == 20 for row in grid)


@pytest.mark.parametrize(
    'name, delimiter', [('PE_0081', ','), ('PE_0082', ','), ('PE_0083', ','), ('PE_0345', ' ')]
)
def test_convert_file_to_matrix_square_on_data(name, delimiter):
    mat = convert_file_to_matrix(str(DATA / name), delimiter=delimiter)
    assert all(len(row) == len(mat) for row in mat)


def test_convert_file_to_matrix_on_data_102():
    mat = convert_file_to_matrix(str(DATA / 'PE_0102'))
    assert len(mat) == 1000
    assert all(len(row) == 6 for row in mat)
