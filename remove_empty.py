import os

print('File already ran')
exit()

def count_lines(filepath):
    with open(filepath, 'r') as infile:
        return len(infile.readlines())

folder = 'solutions'

for sub_folder in sorted(os.listdir(folder)):
    if not sub_folder.startswith('PE_'):
        continue
    sub_folder_path = os.path.join(folder, sub_folder)
    for filename in sorted(os.listdir(sub_folder_path)):
        if not filename.startswith('PE_'):
            continue
        filepath = os.path.join(sub_folder_path, filename)
        num_lines = count_lines(filepath)
        if num_lines > 3:
            continue
        print(filepath, count_lines(filepath))
        os.remove(filepath)
        