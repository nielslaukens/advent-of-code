import math

with open("input.txt") as f:
    seed = f.readline().strip()
    assert seed.startswith('Seed: ')
    seed = seed.split(': ')[1]

    password_start = f.readline().strip()
    assert password_start.startswith('Password start: ')
    password_start = int(password_start.split(': ')[1])
    password_start += 100000000000000

    password_length = f.readline().strip()
    assert password_length.startswith('Password length: ')
    password_length = int(password_length.split(': ')[1])

print(f"{seed=!r}")
print(f"{password_start=!r}")
print(f"{password_length=!r}")

seed_len = len(seed)

def get_seed_index(p: int) -> int:
    if p < seed_len:
        return p

    q = p - seed_len
    # seed (of seed_len) is extended, first by 1 char, then by 2 chars, ...
    # find out the extension bracket q is part of
    # the extension length is sum(k) for k=1 to k=N
    #   N=1 => 1 char extended
    #   N=2 => 1+2=3 chars extended
    #   N   => N*(N+1)/2 chars extended
    # Now find N such that (N-1)*N/2 <= q < N*(N+1)/2
    # => N^2 - N - 2*q <= 0
    # => N = ( -(-1) ± sqrt((-1)^2 - 4*1*(-2q)) ) / (2*1)
    # => N = ( 1 ± sqrt(1 + 8q) ) /2
    n = int((1 + math.sqrt(1 + 8 * q)) / 2)
    assert (n-1)*n/2 <= q < n*(n+1)/2

    pos_in_bracket = q - int((n-1)*n/2)
    pos_from_end_of_bracket = (n-1) - pos_in_bracket

    # for extension 1, we start to copy from character 1 (0)
    # for extension 2, we start to copy from character 2 (1)
    # for extension N, we start to copy from character N (N-1)
    pos_in_full_string = n-1 + pos_from_end_of_bracket

    return get_seed_index(pos_in_full_string)

pw = ""
for p_ in range(password_length):
    p = password_start-1 + p_
    c = get_seed_index(p)
    #print(f"{p} : {c} {seed[c]}")
    pw += seed[c]

print(pw)
