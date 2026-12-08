with open("input.txt") as f:
    seed = f.readline().strip()
    assert seed.startswith('Seed: ')
    seed = seed.split(': ')[1]

    password_start = f.readline().strip()
    assert password_start.startswith('Password start: ')
    password_start = int(password_start.split(': ')[1])

    password_length = f.readline().strip()
    assert password_length.startswith('Password length: ')
    password_length = int(password_length.split(': ')[1])

print(f"{seed=!r}")
print(f"{password_start=!r}")
print(f"{password_length=!r}")

def extend(pw: str, n: int) -> str:
    assert 2*n-1 < len(pw)
    return pw + ''.join(list(reversed(pw[n-1:2*n-1])))

password = seed
n = 1
while len(password) < password_start + password_length:
    password = extend(password, n)
    print(f"{password=!r}")
    n += 1

passw = password[password_start-1:password_start+password_length-1]
print(f"{passw=!r}")