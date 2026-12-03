import itertools

with open("input.txt", "r") as f:
    forest = [
        list(_.strip())
        for _ in f.readlines()
    ]

trees = []
size = (0, 0)
for row, _ in enumerate(forest):
    for col, content in enumerate(_):
        if content == "#":
            trees.append((row, col))
            if size[0] < row:
                size = (row, size[1])
            if size[1] < col:
                size = (size[0], col)

# Consider each tree as a top left corner tree
# That way, we don't double-count squares
squares = 0
for row, col in trees:
    for col2 in range(col+1, size[1]+1):
        if forest[row][col2] == "#":
            # this is our top right corner candidate
            square_size = col2 - col
            try:
                if forest[row+square_size][col] == "#" and forest[row+square_size][col2] == "#":
                    squares += 1
            except IndexError:
                pass

print(squares)
