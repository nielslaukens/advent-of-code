crate_count = {}

with open("input.txt", "r") as f:
    for line in f:
        crate_id = int(line)
        crate_count[crate_id] = crate_count.get(crate_id, 0) + 1

sorted_crate_ids = sorted(crate_count.keys(), key=lambda x: (-crate_count[x], x))
print(sorted_crate_ids)
print(sorted_crate_ids[0] * sorted_crate_ids[1] * sorted_crate_ids[2])