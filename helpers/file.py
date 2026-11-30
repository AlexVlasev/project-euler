def file_lines(filepath: str) -> list[str]:
    with open(filepath, 'r') as infile:
        lines = map(lambda x: x.strip(), infile.readlines())
        return list(lines)


def pyramid(filepath: str) -> list[list[int]]:
    lines = file_lines(filepath)
    lines = [list(map(int, line.strip().split(' '))) for line in lines]
    return lines


def convert_file_to_matrix(filepath: str, delimiter: str = ',') -> list[list[int]]:
    # assumes the file ends in a new line
    mat = []
    lines = file_lines(filepath)
    for line in file_lines(filepath):
        items = line.rstrip().split(delimiter)
        items = filter(lambda x: x != '', lines)
        mat.append(list(map(int, items)))
    return mat
