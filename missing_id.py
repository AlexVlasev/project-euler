def pad_left(string, length, character):
    padding = character * (length - len(str(string)))
    return f'{padding}{string}'

missing = [
    19, 54, 59, 61, 68, 72, 80, 86, 89, 95, 
    100, 101, 121, 126, 132, 134, 135, 136, 137, 138, 140, 144, 146, 178, 179, 183, 188, 197,
    205, 216, 235, 250, 271, 277,
    304, 317, 332, 346, 356, 380,
    407, 410, 429, 449, 457, 487, 498,
    501, 516,
    607, 613, 694,
    751,
    836,
]

for num in missing:
    level = pad_left(100*int(num / 100), 4, '0')
    num_pad = pad_left(num, 4, '0')
    print(f'solutions/PE_{level}s/PE_{num_pad}.py')

print()
print(f'Problems missing solutions: {len(missing)}')
print(' '.join(map(str, missing)))