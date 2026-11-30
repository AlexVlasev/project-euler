from typing import Callable

def pad(string, character, length):
    padding = str(character) * (length - len(str(string)))
    return f'{padding}{string}'


class Table:
    def __init__(self, columns: list[str], data: list, sort_func: Callable | None = None):
        self.columns = columns
        self.data = list(data)
        self.widths = [len(col) for col in columns]
        self.sort_func = sort_func
        for datum in self.data:
            for k, col in enumerate(datum):
                self.widths[k] = max(self.widths[k], len(str(col)))

    def get_row(self, datum, add_divider=False):
        fields = [pad(col, ' ', self.widths[k]) for k, col in enumerate(datum)]
        row = ' | '.join(fields)
        row = f'| {row} |'
        if add_divider:
            row += '\n' + len(row) * '-'
        return row

    def __str__(self):
        header = self.get_row(self.columns)
        divider = len(header) * '-'
        rows = [self.get_row(datum) for datum in self.data]
        if self.sort_func:
            rows.sort(key=self.sort_func)
        lines = [divider, header, divider, *rows, divider]
        return '\n'.join(lines)
