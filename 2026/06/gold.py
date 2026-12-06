import collections

import numpy as np

from tools import matrix_tools, tuple_tools

# GIVEN_COORDS = {
#     1: (11,20),
#     2: (10,22),
#     3: (12,20),
# }
# OUT_COORD_ID = 7
GIVEN_COORDS = {
    1: (47,30),
    2: (29,59),
    3: (56,35),
}
OUT_COORD_ID = 2026

connections = {}

with open("input.txt", "r") as f:
    for line in f.readlines():
        line = line.strip()
        light, connected_to = line.split('-')
        light = int(light)
        connected_to = [
            int(_)
            for _ in connected_to.split(',')
        ]
        connections[light] = connected_to

#pprint(connections)

bidi_connections = {}
for light, connected_to in connections.items():
    bidi_connections.setdefault(light, set())
    bidi_connections[light].update(connected_to)
    for other_side in connected_to:
        bidi_connections.setdefault(other_side, set())
        bidi_connections[other_side].add(light)

#pprint(bidi_connections)

coords = {}
corner = None
to_explore = collections.deque()
# Let's find a corners. Arbitrarily label it (0, 0)
# And pick one of its neighbors, and arbitrarily label it (1, 0)
# The other neighbor gets (0, 1)
for corner, connected_to in bidi_connections.items():
    if len(connected_to) == 2:
        coords[corner] = (0, 0)
        c = list(connected_to)
        coords[c[0]] = (1, 0)
        coords[c[1]] = (0, 1)
        to_explore.extend(c)
        break
assert corner is not None
print(f"Picked corner {corner}")

# Now walk neighbors to give coordinates for each
while to_explore:
    light = to_explore.popleft()
    neighbors_coords = {
        light: coords.get(light)
        for light in bidi_connections[light]
    }

    neighbors_with_coords = []
    for k, v in neighbors_coords.items():
        if v is None:
            if k not in to_explore:
                to_explore.append(k)
        else:
            neighbors_with_coords.append(k)

    if light in coords:
        # bootstrap
        continue

    if len(neighbors_with_coords) == 0:
        raise RuntimeError("No neighbors with known coords")
    elif len(neighbors_with_coords) == 1:
        c = neighbors_coords[neighbors_with_coords[0]]
        if c[0] == 0:
            coords[light] = (0, c[1]+1)
        elif c[1] == 0:
            coords[light] = (c[0]+1, 0)
        else:
            raise RuntimeError("Not on edge")
    elif len(neighbors_with_coords) == 2:
        coords[light] = (
            max(
                neighbors_coords[neighbors_with_coords[0]][0],
                neighbors_coords[neighbors_with_coords[1]][0],
            ),
            max(
                neighbors_coords[neighbors_with_coords[0]][1],
                neighbors_coords[neighbors_with_coords[1]][1],
            ),
        )
    else:
        raise NotImplementedError()

def transform(coord: tuple[int, int]) -> tuple[int, int]:
    a = np.array([*coord, 1])
    o = np.matmul(coord_transform, a)
    return tuple([int(_) for _ in o])

given_coords_lights = list(GIVEN_COORDS.keys())
coord_transform = matrix_tools.transform_matrix([
    (coords[light], GIVEN_COORDS[light])
    for light in given_coords_lights
])

print(coord_transform)

for k, v in GIVEN_COORDS.items():
    print(f"{k}: {coords[k]} {transform(coords[k])} {v}")

# print()
# for light, c in coords.items():
#     print(f"{light}: {c} {transform(c)}")
print(f"{OUT_COORD_ID}: {transform(coords[OUT_COORD_ID])}")
