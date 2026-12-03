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

# Consider each tree as a top (left) corner tree
# That way, we don't double-count squares
# "top (left)" means:
#   * for aligned squares (first part), we look for the top-right corner on the same row as the current tree
#   * for clockwise rotation, we also scan down, but always at least 1 column to the right
#   * for 90º clockwise rotations, we are back to the first case
squares = 0
for row, col in trees:
    for row2 in range(row, size[0]+1):
        for col2 in range(col+1, size[1]+1):
            if forest[row2][col2] == "#":
                # this is our (top) right corner candidate
                square_size = (row2 - row, col2 - col)
                corners = [
                    (row, col),
                    (row2, col2),
                    (row+square_size[1], col-square_size[0]),
                    (row2+square_size[1], col2-square_size[0]),
                ]
                if not all([
                    0 <= corner[0] <= size[0] and 0 <= corner[1] <= size[1]
                    for corner in corners
                ]):
                    continue
                if forest[corners[2][0]][corners[2][1]] == "#" \
                        and forest[corners[3][0]][corners[3][1]] == "#":
                    #print(corners)
                    squares += 1

print(squares)
