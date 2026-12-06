from pprint import pprint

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

# We need the center node. Let's start from the outside, and remove layer by layer
# The outside corners are nodes with only 2 neighbours
while len(bidi_connections) > 1:
    corners = []
    for light, connected_to in bidi_connections.items():
        if len(connected_to) <= 2:
            corners.append(light)
    for corner in corners:
        for other_side in bidi_connections[corner]:
            bidi_connections[other_side].remove(corner)
        del bidi_connections[corner]
    #pprint(bidi_connections)

print(list(bidi_connections.keys())[0])
