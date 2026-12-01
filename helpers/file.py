def file_lines(filepath: str) -> list[str]:
    with open(filepath, 'r') as infile:
        lines = map(lambda x: x.strip(), infile.readlines())
        return list(lines)


def int_rows(filepath: str) -> list[list[int]]:
    # Rows of whitespace-separated integers, skipping blank lines
    return [list(map(int, line.split())) for line in file_lines(filepath) if line]


def convert_file_to_matrix(filepath: str, delimiter: str = ',') -> list[list[int]]:
    # Skips blank lines
    mat = []
    for line in file_lines(filepath):
        if not line:
            continue
        items = filter(lambda x: x != '', line.split(delimiter))
        mat.append(list(map(int, items)))
    return mat
